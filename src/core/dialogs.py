from typing import Protocol, Sequence


class DialogService(Protocol):
    def confirm(self, title: str, message: str) -> bool:
        ...

    def choose(self, title: str, message: str, choices: Sequence[str]) -> str | None:
        ...

    def info(self, title: str, message: str) -> None:
        ...

    def error(self, title: str, message: str) -> None:
        ...
