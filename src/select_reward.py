from __future__ import annotations
import json
from typing import Any
from src.simple_types import Resource


class SelectReward:
    _player_id: int
    _available_resources: list[Resource]
    _selected: bool
    _selected_resource: Resource | None

    def __init__(self, player_id: int, available_resources: list[Resource]) -> None:
        assert len(available_resources) > 0
        self._player_id = player_id
        self._available_resources = available_resources.copy()
        self._selected = False
        self._selected_resource = None

    def can_select(self, player_id: int) -> bool:
        return player_id == self._player_id and not self._selected

    def select_reward(self, player_id: int, resource: Resource) -> bool:
        if not self.can_select(player_id):
            return False

        if resource not in self._available_resources:
            return False

        self._selected = True
        self._selected_resource = resource
        return True

    def get_selected_resource(self) -> Resource | None:
        return self._selected_resource

    def is_selected(self) -> bool:
        return self._selected

    def get_player_id(self) -> int:
        return self._player_id

    def state(self) -> str:
        state: Any = {
            "player_id": self._player_id,
            "available_resources": [r.name for r in self._available_resources],
            "selected": self._selected,
            "selected_resource": self._selected_resource.name if self._selected_resource else None
        }
        return json.dumps(state)
