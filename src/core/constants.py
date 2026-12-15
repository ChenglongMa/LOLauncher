import os

VERSION = "1.3.0"
APP_NAME = "LOLauncher"

DEFAULT_PROCESS_NAME = "League of Legends.exe"

COMMENT_PREFIX = "#"
DEFAULT_QUICK_CHATS = [
    "Hello!",
    "/all press d to see your latency",
    "/all glhf",
    "/all gg",
    "/muteself",
    "/mute all",
    "/remake",
]
QUICK_CHAT_DOC = r"https://www.bilibili.com/read/cv35772066"

HOME_DIR = os.path.expanduser("~")
CONFIG_DIR = os.path.join(HOME_DIR, ".lolauncher")
CONFIG_FILENAME = os.path.join(CONFIG_DIR, "config.json")
GUI_CONFIG_FILENAME = os.path.join(CONFIG_DIR, "gui_config.json")
QUICK_CHAT_FILENAME = os.path.join(CONFIG_DIR, "quick_chat.txt")

HOST = "127.0.0.1"
PORT = 65432
