import json
from typing import Any

import pytest

from src.activation_pattern import ActivationPattern
from src.grid import Grid


class TestActivationPattern:
    def test_activation_pattern_forwards_its_data_when_selected(self) -> None:
        grid = Grid()
        test_pattern = [(0, 0), (0, 0), (-1, 1)]
        activation_pattern = ActivationPattern(grid, test_pattern)

        # Check initial state
        assert not activation_pattern.is_selected()
        state: Any = json.loads(activation_pattern.state())
        assert not state["selected"]
        # JSON converts tuples to lists
        assert state["activations"] == [[0, 0], [0, 0], [-1, 1]]

        # Select pattern
        activation_pattern.select()

        # Check selected state
        assert activation_pattern.is_selected()
        state = json.loads(activation_pattern.state())
        assert state["selected"]

        # Verify grid received the pattern
        grid_state: Any = json.loads(grid.state())
        # JSON converts tuples to lists
        expected = [[0, 0], [0, 0], [-1, 1]]
        assert grid_state["activation_pattern"] == expected

    def test_pattern_cannot_be_activated_twice(self) -> None:
        grid = Grid()
        activation_pattern = ActivationPattern(grid, [(0, 0)])

        activation_pattern.select()

        with pytest.raises(AssertionError):
            activation_pattern.select()

    def test_pattern_is_copied_not_referenced(self) -> None:
        grid = Grid()
        original_pattern = [(1, 1), (2, 2)]
        activation_pattern = ActivationPattern(grid, original_pattern)

        # Mutate original
        original_pattern.clear()

        # Pattern should still be intact
        retrieved = activation_pattern.get_pattern()
        assert len(retrieved) == 2

    def test_get_pattern_returns_copy(self) -> None:
        grid = Grid()
        activation_pattern = ActivationPattern(grid, [(1, 1)])

        pattern1 = activation_pattern.get_pattern()
        pattern2 = activation_pattern.get_pattern()

        # Should be equal but not same object
        assert pattern1 == pattern2
        assert pattern1 is not pattern2

    def test_state_returns_valid_json(self) -> None:
        grid = Grid()
        pattern = [(0, 0), (1, 1), (2, 2)]
        activation_pattern = ActivationPattern(grid, pattern)

        state_str = activation_pattern.state()
        state: Any = json.loads(state_str)

        assert "activations" in state
        assert "selected" in state
        # JSON converts tuples to lists
        assert state["activations"] == [[0, 0], [1, 1], [2, 2]]
        assert not state["selected"]
