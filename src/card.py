from __future__ import annotations
import json
from typing import Any, TYPE_CHECKING
from src.simple_types import Resource

if TYPE_CHECKING:
    from src.effect import Effect


class Card:
    _resources: dict[Resource, int]
    _has_pollution_space: bool
    _pollution_in_space: bool
    _pollution_in_center: bool
    _upper_effect: Effect | None
    _lower_effect: Effect | None

    def __init__(
        self,
        has_pollution_space: bool = False,
        upper_effect: Effect | None = None,
        lower_effect: Effect | None = None
    ) -> None:
        self._resources = {}
        self._has_pollution_space = has_pollution_space
        self._pollution_in_space = False
        self._pollution_in_center = False
        self._upper_effect = upper_effect
        self._lower_effect = lower_effect

    def add_resource(self, resource: Resource, amount: int = 1) -> None:
        assert resource != Resource.POLLUTION
        assert amount > 0
        if resource not in self._resources:
            self._resources[resource] = 0
        self._resources[resource] += amount

    def can_get_resources(self, resources: list[Resource]) -> bool:
        resource_counts: dict[Resource, int] = {}
        for resource in resources:
            assert resource != Resource.POLLUTION
            if resource not in resource_counts:
                resource_counts[resource] = 0
            resource_counts[resource] += 1

        for resource, count in resource_counts.items():
            if self._resources.get(resource, 0) < count:
                return False
        return True

    def pull_resources(self, resources: list[Resource]) -> None:
        assert self.can_get_resources(resources)
        for resource in resources:
            assert resource != Resource.POLLUTION
            self._resources[resource] -= 1
            if self._resources[resource] == 0:
                del self._resources[resource]

    def can_push_pollution_to_space(self) -> bool:
        return self._has_pollution_space and not self._pollution_in_space

    def can_push_pollution_to_center(self) -> bool:
        return not self._pollution_in_center

    def push_pollution_to_space(self) -> None:
        assert self.can_push_pollution_to_space()
        self._pollution_in_space = True

    def push_pollution_to_center(self) -> None:
        assert self.can_push_pollution_to_center()
        self._pollution_in_center = True

    def check_lower(
        self,
        inputs: list[Resource],
        outputs: list[Resource],
        pollution_int: int
    ) -> bool:
        if self._lower_effect is None:
            return False
        return self._lower_effect.check_input(inputs, outputs, pollution_int)

    def check_upper(
        self,
        inputs: list[Resource],
        outputs: list[Resource],
        pollution_int: int
    ) -> bool:
        if self._upper_effect is None:
            return False
        return self._upper_effect.check_input(inputs, outputs, pollution_int)

    def has_assistance(self) -> bool:
        if self._upper_effect and self._upper_effect.has_assistance():
            return True
        if self._lower_effect and self._lower_effect.has_assistance():
            return True
        return False

    def get_upper_effect(self) -> Effect | None:
        return self._upper_effect

    def get_lower_effect(self) -> Effect | None:
        return self._lower_effect

    def is_active(self) -> bool:
        return not self._pollution_in_center

    def state(self) -> str:
        state: Any = {
            "resources": {res.name: count for res, count in self._resources.items()},
            "has_pollution_space": self._has_pollution_space,
            "pollution_in_space": self._pollution_in_space,
            "pollution_in_center": self._pollution_in_center,
            "is_active": self.is_active(),
            "has_upper_effect": self._upper_effect is not None,
            "has_lower_effect": self._lower_effect is not None,
            "has_assistance": self.has_assistance()
        }
        return json.dumps(state)
