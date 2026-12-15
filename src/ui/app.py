import subprocess
import threading
import tkinter as tk
from queue import Empty, SimpleQueue
from tkinter import font, ttk

import pystray
import sv_ttk
from PIL import Image

from assets import get_asset
from core.config import build_app_config, build_gui_config, write_json
from core.constants import (
    APP_NAME,
    CONFIG_FILENAME,
    GUI_CONFIG_FILENAME,
    QUICK_CHAT_DOC,
    QUICK_CHAT_FILENAME,
    VERSION,
)
from core.dialogs import DialogService
from core.platform import get_primary_work_area, get_window_size
from core.quick_chat import create_quick_chat_file
from ui.dialogs import TkDialogService
from ui.quick_chat import QuickChatDialog
from ui.utils import create_warning_label


class App:
    def __init__(
        self,
        config: dict,
        gui_config: dict,
        *,
        root: tk.Tk | None = None,
        dialog: DialogService | None = None,
        config_filename: str = CONFIG_FILENAME,
        gui_config_filename: str = GUI_CONFIG_FILENAME,
        quick_chat_filename: str = QUICK_CHAT_FILENAME,
    ):
        self.root = root if root is not None else tk.Tk()
        self.root.withdraw()
        self.dialog = dialog or TkDialogService(self.root)
        self.config = config
        self.ui_config = gui_config
        self.config_filename = config_filename
        self.gui_config_filename = gui_config_filename
        self.quick_chat_filename = quick_chat_filename
        self.quick_chat_enabled = bool(config.get("QuickChatEnabled", False))
        self.theme = "dark" if "dark" in str(gui_config.get("Theme", "light")).lower() else "light"
        self.ui_events = SimpleQueue()
        self.ui_timer = None
        self.closed = False
        self.scale = round(self.root.winfo_fpixels("1i")) / 96
        self.control_padding = round(10 * self.scale)
        self.layout_padding = round(15 * self.scale)

        self.apply_theme()
        for font_name in font.names(root=self.root):
            font.nametofont(font_name, root=self.root).config(family="Microsoft YaHei UI")
        # Sun Valley declares these fonts in pixels, so Tk's point scaling does not affect them.
        for name, size in (("SunValleyCaptionFont", 12), ("SunValleyBodyFont", 14)):
            font.nametofont(name, root=self.root).configure(size=-round(size * self.scale))
        self.root.title(f"{APP_NAME} v{VERSION}")
        self.root.iconbitmap(get_asset("icon.ico"))
        self.root.protocol("WM_DELETE_WINDOW", self.on_window_closing)
        self.create_status_bar()
        self.create_quick_chat_groupbox()
        self.position_main_window()

        self.quick_chat_dialog = QuickChatDialog(self)
        self.tray_app = self.create_tray_app()
        self.update_quick_chat_controls()
        if self.quick_chat_enabled:
            self.quick_chat_dialog.set_hotkey(self.shortcut_var.get())

    def position_main_window(self) -> None:
        self.root.update_idletasks()
        width = max(round(350 * self.scale), self.root.winfo_reqwidth())
        height = max(round(280 * self.scale), self.root.winfo_reqheight())
        self.root.minsize(width, height)
        self.root.maxsize(max(width, round(400 * self.scale)), max(height, round(380 * self.scale)))
        self.root.geometry(f"{width}x{height}")
        self.root.update_idletasks()

        outer_width, outer_height = get_window_size(int(self.root.wm_frame(), 0)) or (width, height)
        left, top, right, bottom = get_primary_work_area() or (
            0, 0, self.root.winfo_screenwidth(), self.root.winfo_screenheight(),
        )
        x = left + max(0, (right - left - outer_width) // 2)
        y = top + max(0, (bottom - top - outer_height) // 2)
        self.root.geometry(f"+{x}+{y}")

    def create_status_bar(self) -> None:
        self.status_var = tk.StringVar(self.root, value="准备就绪")
        status = ttk.Label(self.root, textvariable=self.status_var, relief=tk.RIDGE, anchor=tk.W, width=1)
        status.pack(side=tk.BOTTOM, fill=tk.X)

    def create_quick_chat_groupbox(self) -> None:
        group = ttk.LabelFrame(self.root, text="一键喊话设置")
        self.warning_label = create_warning_label(
            group, "⚡ 使用前请仔细阅读", "注意事项", self.config.get("QuickChatDoc", QUICK_CHAT_DOC), theme=self.theme,
        )
        self.warning_label.pack(padx=self.control_padding, pady=self.control_padding, fill=tk.X)
        self.quick_chat_var = tk.BooleanVar(self.root, value=self.quick_chat_enabled)
        ttk.Checkbutton(group, text="一键喊话", variable=self.quick_chat_var, style="Switch.TCheckbutton",
                        command=lambda: self.set_quick_chat_enabled(self.quick_chat_var.get())).pack()

        shortcut_frame = ttk.Frame(group)
        ttk.Label(shortcut_frame, text="快捷键").pack(side=tk.LEFT, padx=self.control_padding)
        shortcuts = ["`", "Alt", "Ctrl", "Shift", "Tab"]
        shortcut = self.config.get("QuickChatShortcut", "`")
        if shortcut not in shortcuts:
            shortcuts.append(shortcut)
        self.shortcut_var = tk.StringVar(self.root, value=shortcut)
        self.shortcut_dropdown = ttk.Combobox(shortcut_frame, textvariable=self.shortcut_var, values=shortcuts)
        self.shortcut_dropdown.bind("<<ComboboxSelected>>", self.on_shortcut_changed)
        self.shortcut_dropdown.pack(side=tk.RIGHT)
        shortcut_frame.pack(padx=self.layout_padding)
        self.set_chat_button = ttk.Button(group, text="设置喊话内容", command=self.open_quick_chat_file)
        self.set_chat_button.pack(padx=self.control_padding, pady=self.control_padding, fill=tk.X)
        group.pack(fill=tk.X, padx=self.layout_padding, pady=self.layout_padding)

    def create_tray_app(self) -> pystray.Icon:
        menu = pystray.Menu(
            pystray.MenuItem("显示主窗口", lambda *_: self.post_to_ui(self.show_window), default=True),
            pystray.MenuItem("一键喊话", lambda *_: self.post_to_ui(self.toggle_quick_chat),
                             checked=lambda _: self.quick_chat_enabled),
            pystray.MenuItem("退出", lambda *_: self.post_to_ui(self.exit_app)),
        )
        with Image.open(get_asset("tray_icon.png")) as image:
            return pystray.Icon(APP_NAME, image.copy(), f"{APP_NAME} v{VERSION}", menu)

    def post_to_ui(self, callback) -> None:
        self.ui_events.put(callback)

    def process_ui_events(self) -> None:
        self.ui_timer = self.root.after(75, self.process_ui_events)
        while True:
            try:
                callback = self.ui_events.get_nowait()
            except Empty:
                return
            callback()

    def request_show(self) -> None:
        self.post_to_ui(self.show_window)

    def run(self) -> int:
        self.root.deiconify()
        self.ui_timer = self.root.after(0, self.process_ui_events)
        threading.Thread(target=self.tray_app.run, daemon=True).start()
        try:
            self.root.mainloop()
        finally:
            self.shutdown()
        return 0

    def apply_theme(self) -> None:
        sv_ttk.set_theme(self.theme, self.root)
        style = ttk.Style(self.root)
        for name, padding in (("TButton", (8, 2, 8, 3)), ("TCombobox", (6, 1, 0, 2))):
            style.configure(name, padding=tuple(round(size * self.scale) for size in padding))

    def toggle_quick_chat(self) -> None:
        self.set_quick_chat_enabled(not self.quick_chat_enabled)

    def set_quick_chat_enabled(self, checked: bool) -> None:
        if checked and not self.config.get("QuickChatNoteNotAsk", False):
            decision = self.dialog.choose(
                "启用前的准备", '您是否已根据《注意事项》设置好"无边框"模式？',
                ["已设置好", "还没有", "已设置好，不要再提醒"],
            )
            if decision in (None, "还没有"):
                checked = False
            elif decision == "已设置好，不要再提醒":
                self.config["QuickChatNoteNotAsk"] = True
        self.quick_chat_enabled = checked
        self.update_quick_chat_controls()
        self.tray_app.update_menu()
        if checked:
            self.update_status("一键喊话已启用")
            create_quick_chat_file(self.config_filename)
            self.quick_chat_dialog.set_hotkey(self.shortcut_var.get())
        else:
            self.update_status("一键喊话已禁用")
            self.quick_chat_dialog.disable_hotkey()

    def update_quick_chat_controls(self) -> None:
        self.quick_chat_var.set(self.quick_chat_enabled)
        self.shortcut_dropdown.configure(state="readonly" if self.quick_chat_enabled else tk.DISABLED)
        self.set_chat_button.configure(state=tk.NORMAL if self.quick_chat_enabled else tk.DISABLED)

    def open_quick_chat_file(self) -> None:
        create_quick_chat_file(self.config_filename)
        subprocess.Popen(["notepad.exe", self.quick_chat_filename])

    def on_shortcut_changed(self, _event=None) -> None:
        shortcut = self.shortcut_var.get()
        self.update_status(f"快捷键将被设置为：{shortcut}")
        if self.quick_chat_enabled:
            self.quick_chat_dialog.set_hotkey(shortcut)

    def update_status(self, message: str) -> None:
        self.status_var.set(message)

    def sync_config(self) -> None:
        user_config = {
            key: value
            for key, value in self.config.items()
            if key == "QuickChatNoteNotAsk"
        }
        self.config = build_app_config(
            existing_config=self.config,
            quick_chat_enabled=self.quick_chat_enabled,
            quick_chat_shortcut=self.shortcut_var.get(),
            quick_chat_user_config=user_config,
        )
        write_json(self.config_filename, self.config)
        self.ui_config = build_gui_config(existing_config=self.ui_config, theme=self.theme)
        write_json(self.gui_config_filename, self.ui_config)

    def show_window(self) -> None:
        self.root.deiconify()
        self.root.lift()
        self.root.focus_force()

    def minimize_window(self) -> None:
        self.sync_config()
        self.root.withdraw()

    def on_window_closing(self) -> None:
        self.minimize_window()

    def exit_app(self) -> None:
        if self.dialog.confirm("退出", "退出后将无法使用一键喊话，您确定要退出吗？"):
            self.root.quit()

    def shutdown(self) -> None:
        if self.closed:
            return
        self.closed = True
        if self.ui_timer is not None:
            self.root.after_cancel(self.ui_timer)
        self.quick_chat_dialog.disable_hotkey()
        self.tray_app.stop()
        self.sync_config()
