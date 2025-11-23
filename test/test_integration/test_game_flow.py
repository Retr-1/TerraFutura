from src.game import Game
from src.pile import Pile
from src.card import Card
from src.game_observer import GameObserver
from src.simple_types import GridPosition, CardSource, Resource


class TestGameFlowIntegration:
    """
    Integration test: Complete game flow with 2 players, simplified scenario.
    Tests state transitions, turn management, and basic game mechanics.
    """

    def test_complete_two_player_game(self) -> None:
        # Setup: 2 players, minimal card decks
        visible_i = [Card() for _ in range(4)]
        hidden_i = [Card() for _ in range(20)]
        visible_ii = [Card() for _ in range(4)]
        hidden_ii = [Card() for _ in range(20)]

        # Add effects to cards
        for card in visible_i + hidden_i:
            card.add_resource(Resource.YELLOW, 1)

        pile_i = Pile(visible_i, hidden_i, random_seed=42)
        pile_ii = Pile(visible_ii, hidden_ii, random_seed=42)

        observer = GameObserver()
        messages: dict[int, list[str]] = {0: [], 1: []}

        observer.register_observer(0, lambda msg: messages[0].append(msg))
        observer.register_observer(1, lambda msg: messages[1].append(msg))

        game = Game(2, pile_i, pile_ii, observer, starting_player=0)

        # Verify initial state
        assert game.get_current_player() == 0

        # Player 0's turn 1: Take card and place at (0,0)
        result = game.take_card(
            0, CardSource.DISPLAY_LEVEL_I_0, GridPosition(0, 0))
        assert result

        # Activate card (simplified - position where card was placed)
        result = game.activate_card(0, GridPosition(0, 0))
        assert result

        # End turn
        result = game.end_turn(0)
        assert result
        assert game.get_current_player() == 1

        # Player 1's turn 1
        result = game.take_card(
            1, CardSource.DISPLAY_LEVEL_I_1, GridPosition(0, 0))
        assert result
        result = game.activate_card(1, GridPosition(0, 0))
        assert result
        result = game.end_turn(1)
        assert result
        assert game.get_current_player() == 0

        # Continue for several more turns to complete both players' grids
        # Each player needs 8 more cards (already placed 1 each)
        player_0_positions = [(0, 1), (1, 0), (1, 1),
                              (2, 0), (0, 2), (2, 1), (1, 2), (2, 2)]
        player_1_positions = [(0, 1), (1, 0), (1, 1),
                              (2, 0), (0, 2), (2, 1), (1, 2), (2, 2)]

        for i in range(8):
            # Player 0's turn
            assert game.get_current_player() == 0
            result = game.take_card(
                0,
                CardSource.DISPLAY_LEVEL_I_0,
                GridPosition(player_0_positions[i]
                             [0], player_0_positions[i][1])
            )
            assert result, f"Player 0 turn {i+2}: take_card failed"

            result = game.activate_card(0, GridPosition(
                player_0_positions[i][0], player_0_positions[i][1]))
            assert result, f"Player 0 turn {i+2}: activate_card failed"

            result = game.end_turn(0)
            assert result, f"Player 0 turn {i+2}: end_turn failed"

            # Player 1's turn
            assert game.get_current_player() == 1
            result = game.take_card(
                1,
                CardSource.DISPLAY_LEVEL_I_0,
                GridPosition(player_1_positions[i]
                             [0], player_1_positions[i][1])
            )
            assert result, f"Player 1 turn {i+2}: take_card failed"

            result = game.activate_card(1, GridPosition(
                player_1_positions[i][0], player_1_positions[i][1]))
            assert result, f"Player 1 turn {i+2}: activate_card failed"

            result = game.end_turn(1)
            assert result, f"Player 1 turn {i+2}: end_turn failed"

        # Both players should have completed their 3x3 grids
        # Verify we completed the expected number of turns
        assert game.get_turn_number() >= 18

    def test_discard_mechanic(self) -> None:
        # Test the optional discard action at start of turn
        visible_i = [Card() for _ in range(4)]
        hidden_i = [Card() for _ in range(10)]
        visible_ii = [Card() for _ in range(4)]
        hidden_ii = [Card() for _ in range(10)]

        pile_i = Pile(visible_i, hidden_i, random_seed=42)
        pile_ii = Pile(visible_ii, hidden_ii, random_seed=42)

        observer = GameObserver()
        game = Game(2, pile_i, pile_ii, observer, starting_player=0)

        # Player 0 discards before taking
        result = game.discard_last_card_from_deck(0, "level_i")
        assert result

        # Now must take card
        result = game.take_card(
            0, CardSource.DISPLAY_LEVEL_I_0, GridPosition(0, 0))
        assert result

        result = game.activate_card(0, GridPosition(0, 0))
        assert result

        result = game.end_turn(0)
        assert result
