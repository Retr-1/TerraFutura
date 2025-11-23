# pylint: disable=too-many-instance-attributes, too-many-public-methods
import json
from typing import List, Tuple, Any

import pytest

from terra_futura.activation_pattern import ActivationPattern
from terra_futura.interfaces import InterfaceActivateGrid


class ActivateGridFake(InterfaceActivateGrid):
    activations: list[tuple[int, int]]

    def __init__(self) -> None:
        self.activations = []

    def set_activation_pattern(self, pattern: List[Tuple[int, int]]) -> None:
        self.activations = pattern


class TestActivationPattern:
    # pylint: disable=attribute-defined-outside-init
    def setup_method(self) -> None:
        self.activate_grid: ActivateGridFake = ActivateGridFake()
        self.activation_pattern = ActivationPattern(
            self.activate_grid, [(0, 0), (-1, 1), (0, 0)])

    def check_state(self, activations: List[Tuple[int, int]], is_selected: bool) -> None:
        state: Any = json.loads(self.activation_pattern.state())
        assert state["selected"] == is_selected
        assert sorted(state["activations"]) == sorted(
            [list(x) for x in activations])

    def test_activation_pattern_forwards_its_data_when_selected(self) -> None:
        test_pattern: list[tuple[int, int]] = [(0, 0), (0, 0), (-1, 1)]
        self.check_state(test_pattern, False)
        self.activation_pattern.select()
        self.check_state(test_pattern, True)
        assert sorted(self.activate_grid.activations) == sorted(test_pattern)

    def test_pattern_cannot_be_activated_twice(self) -> None:
        self.activation_pattern.select()
        with pytest.raises(AssertionError):
            self.activation_pattern.select()
