import json
from typing import Any

import pytest

from src.grid import Grid
from src.card import Card
from src.simple_types import GridPosition, Resource


class TestGrid:
    def test_new_grid_is_empty(self) -> None:
        grid = Grid()
        assert grid.get_card(GridPosition(0, 0)) is None
        assert not grid.end_turn()

    def test_can_place_card_at_valid_position(self) -> None:
        grid = Grid()
        card = Card()
        grid.set_card(GridPosition(0, 0), card)
        assert grid.get_card(GridPosition(0, 0)) == card

    def test_cannot_place_card_at_same_position_twice(self) -> None:
        grid = Grid()
        card1 = Card()
        card2 = Card()
        grid.set_card(GridPosition(0, 0), card1)

        with pytest.raises(AssertionError):
            grid.set_card(GridPosition(0, 0), card2)

    def test_grid_respects_3x3_constraint(self) -> None:
        # The 3x3 grid naturally limits rows and columns to 3 cards each
        grid = Grid()
        # Fill row 0 completely
        grid.set_card(GridPosition(0, 0), Card())
        grid.set_card(GridPosition(1, 0), Card())
        grid.set_card(GridPosition(2, 0), Card())

        # Can place in other rows
        grid.set_card(GridPosition(0, 1), Card())
        grid.set_card(GridPosition(1, 1), Card())

        # Fill column 2 completely
        grid.set_card(GridPosition(2, 1), Card())
        grid.set_card(GridPosition(2, 2), Card())

        # Can still place remaining positions
        grid.set_card(GridPosition(0, 2), Card())
        grid.set_card(GridPosition(1, 2), Card())

        assert grid.end_turn()  # All 9 positions filled

    def test_can_place_full_grid(self) -> None:
        grid = Grid()
        for x in range(3):
            for y in range(3):
                grid.set_card(GridPosition(x, y), Card())
        assert grid.end_turn()

    def test_get_row_returns_cards_in_row(self) -> None:
        grid = Grid()
        card1 = Card()
        card2 = Card()
        grid.set_card(GridPosition(0, 0), card1)
        grid.set_card(GridPosition(1, 0), card2)
        grid.set_card(GridPosition(0, 1), Card())

        row = grid.get_row(0)
        assert len(row) == 2
        cards_in_row = [card for _, card in row]
        assert card1 in cards_in_row
        assert card2 in cards_in_row

    def test_get_column_returns_cards_in_column(self) -> None:
        grid = Grid()
        card1 = Card()
        card2 = Card()
        grid.set_card(GridPosition(0, 0), card1)
        grid.set_card(GridPosition(0, 1), card2)
        grid.set_card(GridPosition(1, 0), Card())

        col = grid.get_column(0)
        assert len(col) == 2
        cards_in_col = [card for _, card in col]
        assert card1 in cards_in_col
        assert card2 in cards_in_col

    def test_can_be_activated_returns_false_for_inactive_card(self) -> None:
        grid = Grid()
        card = Card()
        card.push_pollution_to_center()
        grid.set_card(GridPosition(0, 0), card)

        assert not grid.can_be_activated(GridPosition(0, 0))

    def test_can_be_activated_returns_true_for_active_card(self) -> None:
        grid = Grid()
        card = Card()
        grid.set_card(GridPosition(0, 0), card)

        assert grid.can_be_activated(GridPosition(0, 0))

    def test_can_be_activated_returns_false_for_empty_position(self) -> None:
        grid = Grid()
        assert not grid.can_be_activated(GridPosition(0, 0))

    def test_set_activation_pattern(self) -> None:
        grid = Grid()
        pattern = [(0, 0), (1, 1)]
        grid.set_activation_pattern(pattern)

        state_str = grid.state()
        state: Any = json.loads(state_str)
        # JSON converts tuples to lists
        expected = [[0, 0], [1, 1]]
        assert state["activation_pattern"] == expected

    def test_state_returns_valid_json(self) -> None:
        grid = Grid()
        card = Card()
        card.add_resource(Resource.YELLOW, 1)
        grid.set_card(GridPosition(0, 0), card)

        state_str = grid.state()
        state: Any = json.loads(state_str)

        assert state["card_count"] == 1
        assert "(0,0)" in state["cards"]

    def test_cannot_place_outside_grid_bounds(self) -> None:
        grid = Grid()
        with pytest.raises(AssertionError):
            grid.set_card(GridPosition(3, 0), Card())

        with pytest.raises(AssertionError):
            grid.set_card(GridPosition(0, 3), Card())

        with pytest.raises(AssertionError):
            grid.set_card(GridPosition(-1, 0), Card())
