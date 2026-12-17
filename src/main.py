import ctypes
import sys
import tkinter as tk

from core.config import ensure_config_dir, read_json
from core.constants import CONFIG_FILENAME, GUI_CONFIG_FILENAME
from core.platform import instance_event
from ui.app import App
from ui.dialogs import TkDialogService


def main() -> int:
    with instance_event() as show_requested:
        if show_requested is None:
            return 0
        return run_app(show_requested)


def run_app(show_requested) -> int:
    ensure_config_dir()
    ctypes.windll.user32.SetProcessDPIAware()
    root = tk.Tk()
    root.withdraw()
    try:
        dialog = TkDialogService(root)
        config = read_json(CONFIG_FILENAME)
        ui_config = read_json(GUI_CONFIG_FILENAME)
        app = App(config, ui_config, root=root, dialog=dialog)

        def check_show_request():
            if show_requested():
                app.request_show()
            root.after(200, check_show_request)

        check_show_request()
        return app.run()
    finally:
        root.destroy()


if __name__ == "__main__":
    sys.exit(main())
