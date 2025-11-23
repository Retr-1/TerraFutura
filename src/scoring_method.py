from __future__ import annotations
import json
from typing import Any, Optional
from src.simple_types import Resource, GridPosition
from src.grid import Grid


class ScoringMethod:
    _grid: Grid
    _resource_set: Optional[list[Resource]]

    def __init__(self, grid: Grid, resource_set: Optional[list[Resource]]) -> None:
        self._grid = grid
        self._resource_set = resource_set.copy() if resource_set is not None else None

    def calculate_score(self) -> int:
        total_score = 0

        # Resource set scoring
        total_score += self._calculate_set_score()

        # Individual resource values
        total_score += self._calculate_resource_values()

        # Pollution penalties
        total_score -= self._calculate_pollution_penalty()

        return total_score

    def _calculate_set_score(self) -> int:
        if self._resource_set is None or len(self._resource_set) == 0:
            return 0

        # Gather all resources from active cards
        available_resources: dict[Resource, int] = {}
        for _, card in self._get_all_cards():
            if card.is_active():
                for resource in [Resource.YELLOW, Resource.RED, Resource.GREEN,
                                 Resource.GOODS, Resource.FOOD, Resource.CONSTRUCTION]:
                    count = self._count_resource_on_card(card, resource)
                    if count > 0:
                        if resource not in available_resources:
                            available_resources[resource] = 0
                        available_resources[resource] += count

        # Count how many complete sets we can make
        required_counts: dict[Resource, int] = {}
        for resource in self._resource_set:
            if resource not in required_counts:
                required_counts[resource] = 0
            required_counts[resource] += 1

        # Find minimum number of complete sets
        complete_sets = float('inf')
        for resource, required in required_counts.items():
            available = available_resources.get(resource, 0)
            complete_sets = min(complete_sets, available // required)

        if complete_sets == float('inf'):
            complete_sets = 0

        # Each set is worth 10 points (from game rules)
        return int(complete_sets) * 10

    def _calculate_resource_values(self) -> int:
        # Resource values from Reference card
        values = {
            Resource.YELLOW: 1,
            Resource.RED: 1,
            Resource.GREEN: 1,
            Resource.GOODS: 2,
            Resource.FOOD: 2,
            Resource.CONSTRUCTION: 2,
            Resource.MONEY: 0
        }

        total = 0
        for _, card in self._get_all_cards():
            if card.is_active():
                for resource, value in values.items():
                    count = self._count_resource_on_card(card, resource)
                    total += count * value

        return total

    def _calculate_pollution_penalty(self) -> int:
        penalty = 0
        for _, card in self._get_all_cards():
            # -1 VP for each card with at least 1 pollution cube
            state: Any = json.loads(card.state())
            if state["pollution_in_space"] or state["pollution_in_center"]:
                penalty += 1
        return penalty

    def _get_all_cards(self) -> list[tuple[tuple[int, int], Any]]:
        # Get all cards from grid (9 cards in 3x3)
        cards: list[tuple[tuple[int, int], Any]] = []
        for y in range(3):
            for x in range(3):
                card = self._grid.get_card(GridPosition(x, y))
                if card is not None:
                    cards.append(((x, y), card))
        return cards

    def _count_resource_on_card(self, card: Any, resource: Resource) -> int:
        state: Any = json.loads(card.state())
        resources: dict[str, int] = state.get("resources", {})
        return int(resources.get(resource.name, 0))

    def state(self) -> str:
        state: Any = {
            "resource_set": [r.name for r in self._resource_set] if self._resource_set else None,
            "calculated_score": self.calculate_score()
        }
        return json.dumps(state)
