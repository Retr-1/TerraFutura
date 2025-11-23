from __future__ import annotations
import json
from typing import Any, Callable
from src.simple_types import GridPosition, Resource
from src.grid import Grid
from src.card import Card


class ProcessAction:
    _grid: Grid
    _effect_executor: Callable[[Card], tuple[list[Resource], int]]

    def __init__(
        self,
        grid: Grid,
        effect_executor: Callable[[Card], tuple[list[Resource], int]]
    ) -> None:
        self._grid = grid
        self._effect_executor = effect_executor

    def activate_position(self, position: GridPosition) -> bool:
        card = self._grid.get_card(position)
        if card is None:
            return False

        # Get all cards to activate (row + column, card at position counted once)
        cards_to_activate = self._get_activation_set(position)

        # Activate each card
        for pos, card_to_activate in cards_to_activate:
            if self._grid.can_be_activated(pos):
                self._activate_single_card(card_to_activate)

        return True

    def _get_activation_set(self, position: GridPosition) -> list[tuple[GridPosition, Card]]:
        # Get cards in row and column
        row_cards = self._grid.get_row(position.y)
        col_cards = self._grid.get_column(position.x)

        # Combine, removing duplicates (the card at position appears in both)
        activation_set: dict[GridPosition, Card] = {}

        for pos, card in row_cards:
            activation_set[pos] = card

        for pos, card in col_cards:
            if pos not in activation_set:
                activation_set[pos] = card

        return list(activation_set.items())

    def _activate_single_card(self, card: Card) -> None:
        # Execute effect and get produced resources and pollution
        resources, pollution = self._effect_executor(card)

        # Add resources to card
        for resource in resources:
            card.add_resource(resource, 1)

        # Handle pollution - for now just add to card if possible
        for _ in range(pollution):
            if card.can_push_pollution_to_space():
                card.push_pollution_to_space()
            elif card.can_push_pollution_to_center():
                card.push_pollution_to_center()
                break  # Card is now inactive

    def state(self) -> str:
        state: Any = {
            "grid": json.loads(self._grid.state())
        }
        return json.dumps(state)
