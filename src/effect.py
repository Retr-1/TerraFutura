from __future__ import annotations
import json
from typing import Any
from collections import Counter
from src.simple_types import Resource


class Effect:
    def check_input(self, inputs: list[Resource], outputs: list[Resource],
                    pollution_int: int) -> bool:
        raise NotImplementedError

    def has_assistance(self) -> bool:
        raise NotImplementedError

    def state(self) -> str:
        raise NotImplementedError


class TransformationFixed(Effect):
    _from: list[Resource]
    _to: list[Resource]
    _pollution: int

    def __init__(
        self,
        from_resources: list[Resource],
        to_resources: list[Resource],
        pollution: int = 0
    ) -> None:
        self._from = from_resources.copy()
        self._to = to_resources.copy()
        self._pollution = pollution

    def check_input(
        self,
        inputs: list[Resource],
        outputs: list[Resource],
        pollution_int: int
    ) -> bool:
        # Check if inputs match what's required
        if Counter(inputs) != Counter(self._from):
            return False
        # Check if outputs match what's produced
        if Counter(outputs) != Counter(self._to):
            return False
        # Check pollution
        if pollution_int != self._pollution:
            return False
        return True

    def has_assistance(self) -> bool:
        return False

    def state(self) -> str:
        state: Any = {
            "type": "TransformationFixed",
            "from": [r.name for r in self._from],
            "to": [r.name for r in self._to],
            "pollution": self._pollution
        }
        return json.dumps(state)


class ArbitraryBasic(Effect):
    def __init__(self) -> None:
        pass

    def check_input(
        self,
        inputs: list[Resource],
        outputs: list[Resource],
        pollution_int: int
    ) -> bool:
        # No inputs required
        if len(inputs) != 0:
            return False
        # Must produce exactly one resource
        if len(outputs) != 1:
            return False
        # Output must be a raw material or money
        valid_outputs = [Resource.YELLOW, Resource.RED,
                         Resource.GREEN, Resource.MONEY]
        if outputs[0] not in valid_outputs:
            return False
        # No pollution
        if pollution_int != 0:
            return False
        return True

    def has_assistance(self) -> bool:
        return False

    def state(self) -> str:
        state: Any = {
            "type": "ArbitraryBasic",
            "options": ["YELLOW", "RED", "GREEN", "MONEY"]
        }
        return json.dumps(state)


class EffectOr(Effect):
    _upper_effect: Effect
    _lower_effect: Effect

    def __init__(
        self, upper_effect: Effect,
        lower_effect: Effect
    ) -> None:
        self._upper_effect = upper_effect
        self._lower_effect = lower_effect

    def check_input(
        self,
        inputs: list[Resource],
        outputs: list[Resource],
        pollution_int: int
    ) -> bool:
        # Can use either upper or lower effect
        return (self._upper_effect.check_input(inputs, outputs, pollution_int) or
                self._lower_effect.check_input(inputs, outputs, pollution_int))

    def has_assistance(self) -> bool:
        return self._upper_effect.has_assistance() or self._lower_effect.has_assistance()

    def state(self) -> str:
        state: Any = {
            "type": "EffectOr",
            "upper": json.loads(self._upper_effect.state()),
            "lower": json.loads(self._lower_effect.state())
        }
        return json.dumps(state)
