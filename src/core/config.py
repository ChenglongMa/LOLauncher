import json
import os
from typing import Any

from core.constants import CONFIG_DIR, DEFAULT_PROCESS_NAME, QUICK_CHAT_DOC


def ensure_config_dir() -> None:
    os.makedirs(CONFIG_DIR, exist_ok=True)


def read_json(file_path: str) -> dict[str, Any]:
    try:
        if not os.path.exists(file_path):
            return {}
        with open(file_path, "r", encoding="utf-8") as file:
            data = json.load(file)
        return data if isinstance(data, dict) else {}
    except Exception as exc:
        print(f"Error reading {file_path}: {exc}")
        return {}


def write_json(file_path: str, data: dict[str, Any]) -> None:
    os.makedirs(os.path.dirname(os.path.abspath(file_path)), exist_ok=True)
    with open(file_path, "w", encoding="utf-8") as file:
        json.dump(data, file, indent=2, ensure_ascii=False)


def build_app_config(
    *,
    existing_config: dict[str, Any],
    quick_chat_enabled: bool,
    quick_chat_shortcut: str,
    quick_chat_user_config: dict[str, Any] | None = None,
) -> dict[str, Any]:
    config = {
        "Process Name": existing_config.get("Process Name", DEFAULT_PROCESS_NAME),
        "QuickChatEnabled": quick_chat_enabled,
        "QuickChatShortcut": quick_chat_shortcut,
        "QuickChatDoc": QUICK_CHAT_DOC,
    }
    if quick_chat_user_config:
        config.update(quick_chat_user_config)
    return config


def build_gui_config(
    *,
    existing_config: dict[str, Any],
    theme: str,
    quick_chat_ui_config: dict[str, Any] | None = None,
) -> dict[str, Any]:
    config = dict(existing_config)
    config["Theme"] = theme
    if quick_chat_ui_config:
        config.update(quick_chat_ui_config)
    return config
