from src.game import Game
from src.pile import Pile
from src.card import Card
from src.grid import Grid
from src.game_observer import GameObserver
from src.simple_types import GridPosition, CardSource, Resource
from src.scoring_method import ScoringMethod


class TestScoringIntegration:
    """
    Integration test: Focus on scoring mechanics, pollution impact, and end game.
    Tests resource accumulation, pollution penalties, and final scoring.
    """

    def test_game_with_pollution_and_scoring(self) -> None:
        # Setup: 2 players with cards that have resources and pollution
        visible_i = [Card() for _ in range(4)]
        hidden_i = [Card() for _ in range(20)]
        visible_ii = [Card() for _ in range(4)]
        hidden_ii = [Card() for _ in range(20)]

        # Setup cards with specific resources for scoring test
        for i, card in enumerate(visible_i):
            if i == 0:
                card.add_resource(Resource.YELLOW, 2)
            elif i == 1:
                card.add_resource(Resource.RED, 1)
                card.push_pollution_to_center()  # This will be inactive
            elif i == 2:
                card.add_resource(Resource.GOODS, 3)
            elif i == 3:
                card.add_resource(Resource.FOOD, 2)
                card._has_pollution_space = True  # pylint: disable=protected-access
                card.push_pollution_to_space()  # Active but penalized

        pile_i = Pile(visible_i, hidden_i, random_seed=99)
        pile_ii = Pile(visible_ii, hidden_ii, random_seed=99)

        observer = GameObserver()
        game = Game(2, pile_i, pile_ii, observer, starting_player=0)

        # Play one turn for player 0 to place a card
        result = game.take_card(
            0, CardSource.DISPLAY_LEVEL_I_0, GridPosition(0, 0))
        assert result

        result = game.activate_card(0, GridPosition(0, 0))
        assert result

        result = game.end_turn(0)
        assert result

        # Verify player switched
        assert game.get_current_player() == 1

    def test_multiple_players_with_different_strategies(self) -> None:
        # Test 3 players with different card selection strategies
        visible_i = [Card() for _ in range(4)]
        hidden_i = [Card() for _ in range(30)]
        visible_ii = [Card() for _ in range(4)]
        hidden_ii = [Card() for _ in range(30)]

        pile_i = Pile(visible_i, hidden_i, random_seed=12345)
        pile_ii = Pile(visible_ii, hidden_ii, random_seed=12345)

        observer = GameObserver()
        game = Game(3, pile_i, pile_ii, observer, starting_player=0)

        # Play first round for all 3 players
        for player_id in [0, 1, 2]:
            assert game.get_current_player() == player_id

            # Each player takes from different source
            if player_id == 0:
                source = CardSource.DISPLAY_LEVEL_I_0
            elif player_id == 1:
                source = CardSource.DISPLAY_LEVEL_II_1
            else:
                source = CardSource.DECK_LEVEL_I

            result = game.take_card(player_id, source, GridPosition(1, 1))
            assert result

            result = game.activate_card(player_id, GridPosition(1, 1))
            assert result

            result = game.end_turn(player_id)
            assert result

        # After all 3 players, should be back to player 0
        assert game.get_current_player() == 0

    def test_invalid_actions_rejected(self) -> None:
        # Test that invalid actions are properly rejected
        visible_i = [Card() for _ in range(4)]
        hidden_i = [Card() for _ in range(10)]
        visible_ii = [Card() for _ in range(4)]
        hidden_ii = [Card() for _ in range(10)]

        pile_i = Pile(visible_i, hidden_i, random_seed=42)
        pile_ii = Pile(visible_ii, hidden_ii, random_seed=42)

        observer = GameObserver()
        game = Game(2, pile_i, pile_ii, observer, starting_player=0)

        # Wrong player tries to take card
        result = game.take_card(
            1, CardSource.DISPLAY_LEVEL_I_0, GridPosition(0, 0))
        assert not result

        # Correct player takes card
        result = game.take_card(
            0, CardSource.DISPLAY_LEVEL_I_0, GridPosition(0, 0))
        assert result

        # Try to take another card (wrong state)
        result = game.take_card(
            0, CardSource.DISPLAY_LEVEL_I_1, GridPosition(0, 1))
        assert not result

        # Activate and end turn properly
        result = game.activate_card(0, GridPosition(0, 0))
        assert result

        result = game.end_turn(0)
        assert result

        # Now player 1's turn
        assert game.get_current_player() == 1

        # Player 0 tries to act (wrong turn)
        result = game.take_card(
            0, CardSource.DISPLAY_LEVEL_I_0, GridPosition(0, 1))
        assert not result

    def test_scoring_calculation_end_to_end(self) -> None:
        # Create a grid with specific resources and test scoring
        grid = Grid()

        # Card 1: 2 Yellow + 1 Goods
        card1 = Card()
        card1.add_resource(Resource.YELLOW, 2)
        card1.add_resource(Resource.GOODS, 1)
        grid.set_card(GridPosition(0, 0), card1)

        # Card 2: 1 Red with pollution in space
        card2 = Card(has_pollution_space=True)
        card2.add_resource(Resource.RED, 1)
        card2.push_pollution_to_space()
        grid.set_card(GridPosition(1, 0), card2)

        # Card 3: Inactive due to pollution
        card3 = Card()
        card3.add_resource(Resource.FOOD, 5)
        card3.push_pollution_to_center()
        grid.set_card(GridPosition(2, 0), card3)

        # Scoring with set: 2 Yellow + 1 Goods
        scoring = ScoringMethod(
            grid, [Resource.YELLOW, Resource.YELLOW, Resource.GOODS])
        score = scoring.calculate_score()

        # Expected:
        # - 1 complete set: 10 points
        # - Individual resources: 2 Yellow (2) + 1 Goods (2) + 1 Red (1) = 5
        # - Pollution penalties: card2 (-1) + card3 (-1) = -2
        # Total: 10 + 5 - 2 = 13
        assert score == 13
