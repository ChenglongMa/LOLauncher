import ast
from pathlib import Path

from core.config import build_app_config, build_gui_config
from core.constants import QUICK_CHAT_DOC
from core.quick_chat import create_quick_chat_file, parse_quick_chat_lines, read_quick_chat_file


def test_parse_quick_chat_lines_filters_comments_and_blank_lines():
    assert parse_quick_chat_lines(["# comment", " Hello ", "", "  /all gg  "]) == ["Hello", "/all gg"]


def test_create_quick_chat_file_writes_default_messages(tmp_path):
    config_path = tmp_path / "config.json"
    quick_chat_path = create_quick_chat_file(str(config_path))

    assert Path(quick_chat_path).exists()
    assert "Hello!" in read_quick_chat_file(quick_chat_path)


def test_build_app_config_keeps_only_quick_chat_settings():
    config = build_app_config(
        existing_config={
            "Process Name": "League.exe",
            "Locale": "en_US",
            "SettingFile": "settings.yaml",
            "GameClient": "RiotClientServices.exe",
            "Other": "removed",
        },
        quick_chat_enabled=True,
        quick_chat_shortcut="Alt",
        quick_chat_user_config={"QuickChatNoteNotAsk": True},
    )

    assert config == {
        "Process Name": "League.exe",
        "QuickChatEnabled": True,
        "QuickChatShortcut": "Alt",
        "QuickChatDoc": QUICK_CHAT_DOC,
        "QuickChatNoteNotAsk": True,
    }


def test_build_gui_config_keeps_existing_quick_chat_geometry():
    config = build_gui_config(existing_config={"QuickChatX": 42}, theme="dark", quick_chat_ui_config={"QuickChatWidth": 300})

    assert config == {"QuickChatX": 42, "Theme": "dark", "QuickChatWidth": 300}


def test_core_modules_do_not_import_gui_frameworks():
    forbidden = {"tkinter", "easygui", "PySide6", "qfluentwidgets", "pystray"}
    for path in Path("src/core").glob("*.py"):
        module = ast.parse(path.read_text(encoding="utf-8"))
        imports = set()
        for node in ast.walk(module):
            if isinstance(node, ast.Import):
                imports.update(alias.name.split(".")[0] for alias in node.names)
            elif isinstance(node, ast.ImportFrom) and node.module:
                imports.add(node.module.split(".")[0])
        assert not (imports & forbidden), f"{path} imports GUI modules: {imports & forbidden}"


def test_entrypoint_uses_tk_ui_and_has_no_update_check():
    main_source = Path("src/main.py").read_text(encoding="utf-8")

    assert "from ui.app import App" in main_source
    assert "from ui_qt.app import App" not in main_source
    assert "check_for_updates" not in main_source


def test_removed_feature_modules_are_gone():
    assert not Path("src/core/launcher.py").exists()
    assert not Path("src/core/updates.py").exists()
