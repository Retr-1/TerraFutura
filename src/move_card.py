from __future__ import annotations
import json
from typing import Any
from src.simple_types import GridPosition
from src.grid import Grid
from src.pile import Pile


class MoveCard:
    _pile: Pile
    _grid: Grid

    def __init__(self, pile: Pile, grid: Grid) -> None:
        self._pile = pile
        self._grid = grid

    def move_from_display(self, display_index: int, position: GridPosition) -> bool:
        # Validate EVERYTHING before making any changes (atomic operation)
        if display_index < 0 or display_index >= 4:
            return False

        if self._grid.get_card(position) is not None:
            return False

        # Validate position is valid for grid by checking constraints
        if not self._is_valid_grid_position(position):
            return False

        # All validations passed, now perform the atomic operation
        card = self._pile.take_card(display_index)
        self._grid.set_card(position, card)
        return True

    def move_from_deck(self, position: GridPosition) -> bool:
        # Validate EVERYTHING before making any changes (atomic operation)
        if self._grid.get_card(position) is not None:
            return False

        if self._pile.hidden_count() == 0:
            return False

        # Validate position is valid for grid
        if not self._is_valid_grid_position(position):
            return False

        # All validations passed, now perform the atomic operation
        card = self._pile.take_from_deck()
        self._grid.set_card(position, card)
        return True

    def _is_valid_grid_position(self, position: GridPosition) -> bool:
        # Check bounds
        if not (0 <= position.x <= 2 and 0 <= position.y <= 2):
            return False

        # Check if position is already occupied
        if self._grid.get_card(position) is not None:
            return False

        # Check row and column constraints (max 3 per row/column)
        row_count = len(self._grid.get_row(position.y))
        col_count = len(self._grid.get_column(position.x))

        if row_count >= 3 or col_count >= 3:
            return False

        return True

    def state(self) -> str:
        state: Any = {
            "pile": json.loads(self._pile.state()),
            "grid": json.loads(self._grid.state())
        }
        return json.dumps(state)
