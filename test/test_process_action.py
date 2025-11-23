import json
from typing import Any
from src.process_action import ProcessAction
from src.grid import Grid
from src.card import Card
from src.simple_types import GridPosition, Resource


class TestProcessAction:
    def test_activate_position_activates_row_and_column(self) -> None:
        grid = Grid()
        # Create a 3x3 grid
        for x in range(3):
            for y in range(3):
                grid.set_card(GridPosition(x, y), Card())

        activated_positions: list[GridPosition] = []

        def track_activation(card: Card) -> tuple[list[Resource], int]:
            # Find which position this card is at
            for x in range(3):
                for y in range(3):
                    if grid.get_card(GridPosition(x, y)) == card:
                        activated_positions.append(GridPosition(x, y))
            return ([], 0)

        process_action = ProcessAction(grid, track_activation)
        process_action.activate_position(GridPosition(1, 1))

        # Should activate row 1 and column 1
        # That's positions: (0,1), (1,1), (2,1), (1,0), (1,2)
        assert len(activated_positions) == 5
        assert GridPosition(0, 1) in activated_positions
        assert GridPosition(1, 1) in activated_positions
        assert GridPosition(2, 1) in activated_positions
        assert GridPosition(1, 0) in activated_positions
        assert GridPosition(1, 2) in activated_positions

    def test_activate_corner_position(self) -> None:
        grid = Grid()
        # Place cards at corner
        grid.set_card(GridPosition(0, 0), Card())
        grid.set_card(GridPosition(1, 0), Card())
        grid.set_card(GridPosition(0, 1), Card())

        activated_count = [0]

        def count_activation(_card: Card) -> tuple[list[Resource], int]:
            activated_count[0] += 1
            return ([], 0)

        process_action = ProcessAction(grid, count_activation)
        process_action.activate_position(GridPosition(0, 0))

        # Should activate 3 cards: (0,0), (1,0), (0,1)
        assert activated_count[0] == 3

    def test_resources_added_to_cards(self) -> None:
        grid = Grid()
        card = Card()
        grid.set_card(GridPosition(0, 0), Card())
        grid.set_card(GridPosition(1, 0), card)

        def produce_resources(_c: Card) -> tuple[list[Resource], int]:
            return ([Resource.YELLOW, Resource.RED], 0)

        process_action = ProcessAction(grid, produce_resources)
        process_action.activate_position(GridPosition(0, 0))

        # Card at (1,0) should have resources
        assert card.can_get_resources([Resource.YELLOW])
        assert card.can_get_resources([Resource.RED])

    def test_pollution_handled(self) -> None:
        grid = Grid()
        card = Card(has_pollution_space=True)
        grid.set_card(GridPosition(0, 0), card)

        def produce_pollution(_c: Card) -> tuple[list[Resource], int]:
            return ([], 1)

        process_action = ProcessAction(grid, produce_pollution)
        process_action.activate_position(GridPosition(0, 0))

        # Pollution should be in space
        state: Any = json.loads(card.state())
        assert state["pollution_in_space"]
        assert state["is_active"]

    def test_pollution_deactivates_card_when_no_space(self) -> None:
        grid = Grid()
        card = Card(has_pollution_space=False)
        grid.set_card(GridPosition(0, 0), card)

        def produce_pollution(_c: Card) -> tuple[list[Resource], int]:
            return ([], 1)

        process_action = ProcessAction(grid, produce_pollution)
        process_action.activate_position(GridPosition(0, 0))

        assert not card.is_active()

    def test_inactive_cards_not_activated(self) -> None:
        grid = Grid()
        active_card = Card()
        inactive_card = Card()
        inactive_card.push_pollution_to_center()

        grid.set_card(GridPosition(0, 0), active_card)
        grid.set_card(GridPosition(1, 0), inactive_card)

        activated_cards: list[Card] = []

        def track_cards(card: Card) -> tuple[list[Resource], int]:
            activated_cards.append(card)
            return ([], 0)

        process_action = ProcessAction(grid, track_cards)
        process_action.activate_position(GridPosition(0, 0))

        # Only active card should be activated
        assert active_card in activated_cards
        assert inactive_card not in activated_cards

    def test_activate_nonexistent_position_fails(self) -> None:
        grid = Grid()
        process_action = ProcessAction(grid, lambda c: ([], 0))

        result = process_action.activate_position(GridPosition(0, 0))
        assert not result

    def test_card_at_intersection_activated_once(self) -> None:
        grid = Grid()
        center_card = Card()
        grid.set_card(GridPosition(1, 1), center_card)
        grid.set_card(GridPosition(0, 1), Card())
        grid.set_card(GridPosition(1, 0), Card())

        activation_count: dict[Card, int] = {}

        def count_per_card(card: Card) -> tuple[list[Resource], int]:
            if card not in activation_count:
                activation_count[card] = 0
            activation_count[card] += 1
            return ([], 0)

        process_action = ProcessAction(grid, count_per_card)
        process_action.activate_position(GridPosition(1, 1))

        # Center card should be activated exactly once
        assert activation_count.get(center_card, 0) == 1

    def test_multiple_resources_added(self) -> None:
        grid = Grid()
        card = Card()
        grid.set_card(GridPosition(0, 0), card)

        def produce_many(_c: Card) -> tuple[list[Resource], int]:
            return ([Resource.YELLOW, Resource.YELLOW, Resource.RED], 0)

        process_action = ProcessAction(grid, produce_many)
        process_action.activate_position(GridPosition(0, 0))

        assert card.can_get_resources(
            [Resource.YELLOW, Resource.YELLOW, Resource.RED])

    def test_state_returns_valid_json(self) -> None:
        grid = Grid()
        grid.set_card(GridPosition(0, 0), Card())
        process_action = ProcessAction(grid, lambda c: ([], 0))

        state_str = process_action.state()
        state: Any = json.loads(state_str)

        assert "grid" in state
        assert state["grid"]["card_count"] == 1
