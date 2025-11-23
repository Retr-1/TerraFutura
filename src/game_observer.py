from __future__ import annotations
from typing import Callable


class GameObserver:
    _observers: dict[int, Callable[[str], None]]

    def __init__(self) -> None:
        self._observers = {}

    def register_observer(self, player_id: int, observer: Callable[[str], None]) -> None:
        self._observers[player_id] = observer

    def notify(self, player_id: int, message: str) -> None:
        if player_id in self._observers:
            self._observers[player_id](message)

    def notify_all(self, message: str) -> None:
        for observer in self._observers.values():
            observer(message)
