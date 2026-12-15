import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))


class FakeDialog:
    def __init__(self, choices=None, text=None, file_path=None):
        self.choices = list(choices or [])
        self.text = text
        self.file_path = file_path
        self.messages = []

    def confirm(self, title, message):
        self.messages.append((title, message))
        return bool(self.choices.pop(0)) if self.choices else True

    def choose(self, title, message, choices):
        self.messages.append((title, message, tuple(choices)))
        return self.choices.pop(0) if self.choices else choices[0]

    def info(self, title, message):
        self.messages.append((title, message))

    def error(self, title, message):
        self.messages.append((title, message))
