from __future__ import annotations
import json
from typing import Any, Optional
from src.simple_types import GridPosition
from src.card import Card


class Grid:
    _cards: dict[GridPosition, Card]
    _activation_pattern: Optional[list[tuple[int, int]]]

    def __init__(self) -> None:
        self._cards = {}
        self._activation_pattern = None

    def set_card(self, position: GridPosition, card: Card) -> None:
        assert self._can_place_at(position)
        self._cards[position] = card

    def get_card(self, position: GridPosition) -> Optional[Card]:
        return self._cards.get(position)

    def can_be_activated(self, position: GridPosition) -> bool:
        card = self.get_card(position)
        return card is not None and card.is_active()

    def get_row(self, row: int) -> list[tuple[GridPosition, Card]]:
        result: list[tuple[GridPosition, Card]] = []
        for pos, card in self._cards.items():
            if pos.y == row:
                result.append((pos, card))
        return result

    def get_column(self, col: int) -> list[tuple[GridPosition, Card]]:
        result: list[tuple[GridPosition, Card]] = []
        for pos, card in self._cards.items():
            if pos.x == col:
                result.append((pos, card))
        return result

    def set_activation_pattern(self, pattern: list[tuple[int, int]]) -> None:
        self._activation_pattern = pattern.copy()

    def get_pattern_positions(self, anchor: GridPosition) -> list[GridPosition]:
        """
        Apply stored activation pattern relative to anchor position.
        Returns list of valid positions that exist and can be activated.
        """
        if self._activation_pattern is None:
            return []

        positions: list[GridPosition] = []
        for (dx, dy) in self._activation_pattern:
            x = anchor.x + dx
            y = anchor.y + dy

            # Check if position is within grid bounds
            if 0 <= x <= 2 and 0 <= y <= 2:
                pos = GridPosition(x, y)
                # Only include if position has a card
                if pos in self._cards:
                    positions.append(pos)

        return positions

    def end_turn(self) -> bool:
        return len(self._cards) == 9

    def state(self) -> str:
        state: Any = {
            "cards": {
                str(pos): card.state()
                for pos, card in self._cards.items()
            },
            "card_count": len(self._cards),
            "activation_pattern": self._activation_pattern
        }
        return json.dumps(state)

    def _can_place_at(self, position: GridPosition) -> bool:
        if position in self._cards:
            return False

        if not (0 <= position.x <= 2 and 0 <= position.y <= 2):
            return False

        row_count = sum(1 for pos in self._cards if pos.y == position.y)
        col_count = sum(1 for pos in self._cards if pos.x == position.x)

        if row_count >= 3 or col_count >= 3:
            return False

        return True
