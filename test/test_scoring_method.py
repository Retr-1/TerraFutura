import json
from typing import Any
from src.scoring_method import ScoringMethod
from src.grid import Grid
from src.card import Card
from src.simple_types import GridPosition, Resource


class TestScoringMethod:
    def test_empty_grid_scores_zero(self) -> None:
        grid = Grid()
        scoring = ScoringMethod(grid, [Resource.YELLOW])

        score = scoring.calculate_score()
        assert score == 0

    def test_single_resource_value(self) -> None:
        grid = Grid()
        card = Card()
        card.add_resource(Resource.YELLOW, 1)  # Worth 1 point
        grid.set_card(GridPosition(0, 0), card)

        scoring = ScoringMethod(grid, [])
        score = scoring.calculate_score()
        assert score == 1

    def test_product_resources_worth_two_points(self) -> None:
        grid = Grid()
        card = Card()
        card.add_resource(Resource.GOODS, 1)  # Worth 2 points
        card.add_resource(Resource.FOOD, 1)   # Worth 2 points
        card.add_resource(Resource.CONSTRUCTION, 1)  # Worth 2 points
        grid.set_card(GridPosition(0, 0), card)

        scoring = ScoringMethod(grid, [])
        score = scoring.calculate_score()
        assert score == 6

    def test_money_has_no_value(self) -> None:
        grid = Grid()
        card = Card()
        card.add_resource(Resource.MONEY, 10)
        grid.set_card(GridPosition(0, 0), card)

        scoring = ScoringMethod(grid, [])
        score = scoring.calculate_score()
        assert score == 0

    def test_resource_set_scoring(self) -> None:
        grid = Grid()
        card = Card()
        card.add_resource(Resource.YELLOW, 2)
        card.add_resource(Resource.RED, 1)
        grid.set_card(GridPosition(0, 0), card)

        # Set requires 2 Yellow + 1 Red = 10 points per set
        scoring = ScoringMethod(
            grid, [Resource.YELLOW, Resource.YELLOW, Resource.RED])
        score = scoring.calculate_score()

        # 1 complete set (10 points) + individual values (2*1 + 1*1 = 3) = 13
        assert score == 13

    def test_multiple_complete_sets(self) -> None:
        grid = Grid()
        card = Card()
        card.add_resource(Resource.YELLOW, 4)
        card.add_resource(Resource.RED, 2)
        grid.set_card(GridPosition(0, 0), card)

        # Set requires 2 Yellow + 1 Red
        # Can complete 2 sets with 4 Yellow and 2 Red
        scoring = ScoringMethod(
            grid, [Resource.YELLOW, Resource.YELLOW, Resource.RED])
        score = scoring.calculate_score()

        # 2 complete sets (20 points) + individual values (4*1 + 2*1 = 6) = 26
        assert score == 26

    def test_incomplete_set_only_counts_individuals(self) -> None:
        grid = Grid()
        card = Card()
        card.add_resource(Resource.YELLOW, 1)
        grid.set_card(GridPosition(0, 0), card)

        # Need 2 Yellow but only have 1
        scoring = ScoringMethod(grid, [Resource.YELLOW, Resource.YELLOW])
        score = scoring.calculate_score()

        # 0 complete sets + 1 individual Yellow (1 point) = 1
        assert score == 1

    def test_pollution_penalty(self) -> None:
        grid = Grid()
        card1 = Card(has_pollution_space=True)
        card1.push_pollution_to_space()
        card1.add_resource(Resource.YELLOW, 5)

        card2 = Card()
        card2.push_pollution_to_center()
        card2.add_resource(Resource.RED, 5)

        grid.set_card(GridPosition(0, 0), card1)
        grid.set_card(GridPosition(1, 0), card2)

        scoring = ScoringMethod(grid, [])
        score = scoring.calculate_score()

        # card1: 5 Yellow (5 points) - 1 pollution penalty = 4
        # card2: inactive (0 points) - 1 pollution penalty = -1
        # Total: 3
        assert score == 3

    def test_inactive_cards_not_scored(self) -> None:
        grid = Grid()
        active_card = Card()
        active_card.add_resource(Resource.YELLOW, 3)

        inactive_card = Card()
        inactive_card.add_resource(Resource.RED, 5)
        inactive_card.push_pollution_to_center()

        grid.set_card(GridPosition(0, 0), active_card)
        grid.set_card(GridPosition(1, 0), inactive_card)

        scoring = ScoringMethod(grid, [])
        score = scoring.calculate_score()

        # Only active card counts: 3 Yellow (3 points)
        # Inactive card has pollution penalty: -1
        # Total: 2
        assert score == 2

    def test_mixed_resources_across_multiple_cards(self) -> None:
        grid = Grid()

        card1 = Card()
        card1.add_resource(Resource.YELLOW, 2)
        card1.add_resource(Resource.GOODS, 1)

        card2 = Card()
        card2.add_resource(Resource.YELLOW, 1)
        card2.add_resource(Resource.RED, 1)

        grid.set_card(GridPosition(0, 0), card1)
        grid.set_card(GridPosition(1, 0), card2)

        scoring = ScoringMethod(grid, [Resource.YELLOW, Resource.GOODS])
        score = scoring.calculate_score()

        # 1 complete set (10 points)
        # Individuals: 3 Yellow (3) + 1 Red (1) + 1 Goods (2) = 6
        # Total: 16
        assert score == 16

    def test_state_returns_valid_json(self) -> None:
        grid = Grid()
        card = Card()
        card.add_resource(Resource.YELLOW, 1)
        grid.set_card(GridPosition(0, 0), card)

        scoring = ScoringMethod(grid, [Resource.YELLOW])
        state_str = scoring.state()
        state: Any = json.loads(state_str)

        assert "resource_set" in state
        assert "calculated_score" in state
        assert state["resource_set"] == ["YELLOW"]
        assert isinstance(state["calculated_score"], int)

    def test_no_set_defined_only_individual_values(self) -> None:
        grid = Grid()
        card = Card()
        card.add_resource(Resource.GOODS, 3)
        card.add_resource(Resource.FOOD, 2)
        grid.set_card(GridPosition(0, 0), card)

        scoring = ScoringMethod(grid, [])
        score = scoring.calculate_score()

        # 3 Goods (6 points) + 2 Food (4 points) = 10
        assert score == 10
