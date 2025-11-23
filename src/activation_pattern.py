from __future__ import annotations
import json
from typing import Any
from src.grid import Grid


class ActivationPattern:
    _pattern: list[tuple[int, int]]
    _selected: bool
    _grid: Grid

    def __init__(self, grid: Grid, pattern: list[tuple[int, int]]) -> None:
        self._grid = grid
        self._pattern = pattern.copy()
        self._selected = False

    def select(self) -> None:
        assert not self._selected
        self._grid.set_activation_pattern(self._pattern)
        self._selected = True

    def is_selected(self) -> bool:
        return self._selected

    def get_pattern(self) -> list[tuple[int, int]]:
        return self._pattern.copy()

    def state(self) -> str:
        state: Any = {
            "activations": self._pattern,
            "selected": self._selected,
        }
        return json.dumps(state)
