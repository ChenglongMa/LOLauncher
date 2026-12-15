import threading

import pytest

tk = pytest.importorskip("tkinter")

from core.config import read_json
from ui.app import App
from conftest import FakeDialog


@pytest.fixture(scope="module")
def tk_root():
    try:
        root = tk.Tk()
    except tk.TclError as error:
        pytest.skip(f"Tk display is unavailable: {error}")
    root.withdraw()
    yield root
    root.destroy()


@pytest.fixture
def make_app(tk_root, tmp_path, mocker):
    root = tk_root
    mocker.patch.object(App, "create_tray_app")
    app = None

    def create(config=None, gui_config=None, dialog=None):
        nonlocal app
        app = App(
            config or {},
            gui_config or {},
            root=root,
            dialog=dialog or FakeDialog(),
            config_filename=str(tmp_path / "config.json"),
            gui_config_filename=str(tmp_path / "gui_config.json"),
            quick_chat_filename=str(tmp_path / "quick_chat.txt"),
        )
        return app

    yield create
    try:
        if app is not None:
            app.shutdown()
    finally:
        root.withdraw()
        for widget in root.winfo_children():
            widget.destroy()


def test_tk_app_only_shows_quick_chat_controls(make_app):
    app = make_app(config={"Locale": "en_US", "SettingFile": "manual.yaml", "GameClient": "RiotClient.exe"})

    assert app.root.title().startswith("LOLauncher")
    assert not app.quick_chat_var.get()
    assert str(app.shortcut_dropdown["state"]) == "disabled"
    assert str(app.set_chat_button["state"]) == "disabled"
    assert not hasattr(app, "locale_dropdown")
    assert not hasattr(app, "launch_button")
    assert not hasattr(app, "launch_image")


def test_quick_chat_enable_updates_controls_and_tray(make_app, mocker):
    app = make_app(dialog=FakeDialog(choices=["已设置好，不要再提醒"]))
    set_hotkey = mocker.patch.object(app.quick_chat_dialog, "set_hotkey")

    app.set_quick_chat_enabled(True)

    assert app.quick_chat_var.get()
    assert str(app.shortcut_dropdown["state"]) == "readonly"
    assert str(app.set_chat_button["state"]) == "normal"
    assert app.config["QuickChatNoteNotAsk"] is True
    app.tray_app.update_menu.assert_called_once()
    set_hotkey.assert_called_once_with(app.shortcut_var.get())


def test_quick_chat_decline_reverts_switch(make_app):
    app = make_app(dialog=FakeDialog(choices=["还没有"]))
    app.quick_chat_var.set(True)

    app.set_quick_chat_enabled(True)

    assert not app.quick_chat_var.get()
    assert not app.quick_chat_enabled
    assert str(app.shortcut_dropdown["state"]) == "disabled"


def test_sync_config_removes_non_quick_chat_fields(make_app):
    app = make_app(
        config={
            "Locale": "zh_CN",
            "SettingFile": "manual.yaml",
            "GameClient": "RiotClientServices.exe",
            "Process Name": "League.exe",
            "QuickChatNoteNotAsk": True,
        },
        gui_config={"Theme": "dark", "QuickChatX": 55, "QuickChatHeight": 220},
    )
    app.shortcut_var.set("Alt")
    app.sync_config()

    saved = read_json(app.config_filename)
    assert saved["QuickChatShortcut"] == "Alt"
    assert saved["Process Name"] == "League.exe"
    assert saved["QuickChatNoteNotAsk"] is True
    for removed in ("Locale", "SettingFile", "GameClient"):
        assert removed not in saved
    assert read_json(app.gui_config_filename) == {"Theme": "dark", "QuickChatX": 55, "QuickChatHeight": 220}


def test_show_request_from_worker_is_handled_by_tk_thread(make_app, mocker):
    app = make_app()
    current_thread = threading.current_thread()
    threads = []
    show = mocker.patch.object(app, "show_window", side_effect=lambda: threads.append(threading.current_thread()))
    worker = threading.Thread(target=app.request_show)
    worker.start()
    worker.join()

    show.assert_not_called()
    app.process_ui_events()
    show.assert_called_once()
    assert threads == [current_thread]
