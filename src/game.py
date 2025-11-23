from __future__ import annotations
import json
from typing import Any
from enum import Enum, auto
from src.terra_futura_interface import TerraFuturaInterface
from src.simple_types import GridPosition, CardSource, Resource
from src.grid import Grid
from src.pile import Pile
from src.move_card import MoveCard
from src.process_action import ProcessAction
from src.game_observer import GameObserver
from src.select_reward import SelectReward
from src.activation_pattern import ActivationPattern
from src.scoring_method import ScoringMethod


class GameState(Enum):
    TAKE_CARD_NO_CARD_DISCARDED = auto()
    TAKE_CARD_CARD_DISCARDED = auto()
    ACTIVATE_CARD = auto()
    SELECT_REWARD = auto()
    SELECT_ACTIVATION_PATTERN = auto()
    SELECT_SCORING_METHOD = auto()
    FINISH = auto()


class Game(TerraFuturaInterface):
    # pylint: disable=too-many-instance-attributes
    _state: GameState
    _current_player: int
    _num_players: int
    _turn_number: int
    _grids: dict[int, Grid]
    _piles: dict[str, Pile]  # "level_i" and "level_ii"
    _observer: GameObserver
    _pending_reward: SelectReward | None
    _activation_patterns: dict[int, list[ActivationPattern]]
    _scoring_cards: dict[int, list[ScoringMethod]]
    _starting_player: int
    _players_selected_pattern: set[int]
    _players_selected_scoring: set[int]
    _selected_scoring_methods: dict[int, ScoringMethod]

    # pylint: disable=too-many-arguments,too-many-positional-arguments
    def __init__(
        self,
        num_players: int,
        pile_level_i: Pile,
        pile_level_ii: Pile,
        observer: GameObserver,
        starting_player: int = 0
    ) -> None:
        self._state = GameState.TAKE_CARD_NO_CARD_DISCARDED
        self._current_player = starting_player
        self._num_players = num_players
        self._turn_number = 1
        self._grids = {i: Grid() for i in range(num_players)}
        self._piles = {"level_i": pile_level_i, "level_ii": pile_level_ii}
        self._observer = observer
        self._pending_reward = None
        self._activation_patterns = {}
        self._scoring_cards = {}
        self._starting_player = starting_player
        self._players_selected_pattern = set()
        self._players_selected_scoring = set()
        self._selected_scoring_methods = {}

    def discard_last_card_from_deck(self, player_id: int, deck: str) -> bool:
        if not self._validate_player_turn(player_id):
            return False
        if self._state != GameState.TAKE_CARD_NO_CARD_DISCARDED:
            return False
        if deck not in self._piles:
            return False

        pile = self._piles[deck]
        if not pile.can_discard_oldest():
            return False

        pile.discard_oldest()
        self._state = GameState.TAKE_CARD_CARD_DISCARDED
        return True

    def take_card(
        self,
        player_id: int,
        source: CardSource,
        destination: GridPosition
    ) -> bool:
        if not self._validate_player_turn(player_id):
            return False
        if self._state not in [GameState.TAKE_CARD_NO_CARD_DISCARDED,
                               GameState.TAKE_CARD_CARD_DISCARDED]:
            return False

        # Map source to pile and index
        pile_key, index = self._parse_card_source(source)
        if pile_key is None or pile_key not in self._piles:
            return False

        pile = self._piles[pile_key]
        grid = self._grids[player_id]
        move_card = MoveCard(pile, grid)

        success = False
        if index is not None:
            success = move_card.move_from_display(index, destination)
        else:
            success = move_card.move_from_deck(destination)

        if success:
            self._state = GameState.ACTIVATE_CARD
            return True
        return False

    def activate_card(self, player_id: int, card: GridPosition) -> bool:
        if not self._validate_player_turn(player_id):
            return False
        if self._state != GameState.ACTIVATE_CARD:
            return False

        grid = self._grids[player_id]

        # Simple effect executor for now (no assistance)
        def simple_executor(_unused: Any) -> tuple[list[Resource], int]:
            # Placeholder - would use card's effect
            return ([], 0)

        process_action = ProcessAction(grid, simple_executor)
        if process_action.activate_position(card):
            # Stay in ACTIVATE_CARD state (can activate multiple times)
            return True
        return False

    def end_turn(self, player_id: int) -> bool:
        if not self._validate_player_turn(player_id):
            return False
        if self._state != GameState.ACTIVATE_CARD:
            return False

        grid = self._grids[player_id]

        # Check if turn 9 (last card placed)
        if grid.end_turn():
            # Check if all players finished
            all_finished = all(self._grids[p].end_turn()
                               for p in range(self._num_players))
            if all_finished:
                self._state = GameState.SELECT_ACTIVATION_PATTERN
            else:
                self._next_player()
                self._state = GameState.TAKE_CARD_NO_CARD_DISCARDED
        else:
            self._next_player()
            self._state = GameState.TAKE_CARD_NO_CARD_DISCARDED

        self._turn_number += 1
        return True

    def register_activation_patterns(
        self,
        player_id: int,
        patterns: list[ActivationPattern]
    ) -> None:
        """Register activation patterns for a player (for testing/initialization)"""
        self._activation_patterns[player_id] = patterns

    def register_scoring_cards(self, player_id: int, scoring_cards: list[ScoringMethod]) -> None:
        """Register scoring cards for a player (for testing/initialization)"""
        self._scoring_cards[player_id] = scoring_cards

    def set_activation_pattern(self, player_id: int, pattern_index: int) -> bool:
        if self._state != GameState.SELECT_ACTIVATION_PATTERN:
            return False
        if player_id not in self._activation_patterns:
            return False
        if pattern_index >= len(self._activation_patterns[player_id]):
            return False
        if player_id in self._players_selected_pattern:
            return False  # Already selected

        pattern = self._activation_patterns[player_id][pattern_index]
        pattern.select()
        self._players_selected_pattern.add(player_id)

        # Apply pattern activation immediately
        grid = self._grids[player_id]
        # For now, use a default anchor - pattern defines relative positions
        # In a full implementation, player would choose anchor position
        # Using (1,1) as default center anchor
        positions = grid.get_pattern_positions(GridPosition(1, 1))

        # Activate cards at these positions
        def simple_executor(_unused: Any) -> tuple[list[Resource], int]:
            # Placeholder - would use card's effect
            return ([], 0)

        process_action = ProcessAction(grid, simple_executor)
        for pos in positions:
            process_action.activate_position(pos)

        # Check if all players have selected patterns
        if len(self._players_selected_pattern) == self._num_players:
            self._state = GameState.SELECT_SCORING_METHOD
            self._current_player = self._starting_player  # Reset to starting player

        return True

    def select_reward(self, player_id: int, resource: str) -> bool:
        """
        Stub for assistance mechanic (not implemented in simplified version).
        Will be used when ProcessActionAssistance is implemented.
        """
        if self._state != GameState.SELECT_REWARD:
            return False
        if self._pending_reward is None:
            return False

        # This would integrate with SelectReward class
        # For now, just return False as assistance is not implemented
        return False

    def set_scoring(self, player_id: int, scoring_index: int) -> bool:
        if self._state != GameState.SELECT_SCORING_METHOD:
            return False
        if player_id not in self._scoring_cards:
            return False
        if scoring_index >= len(self._scoring_cards[player_id]):
            return False
        if player_id in self._players_selected_scoring:
            return False  # Already selected

        # Store the selected scoring method for this player
        scoring_method = self._scoring_cards[player_id][scoring_index]
        self._selected_scoring_methods[player_id] = scoring_method
        self._players_selected_scoring.add(player_id)

        # Check if all players have selected scoring
        if len(self._players_selected_scoring) == self._num_players:
            self._state = GameState.FINISH

        return True

    def get_score(self, player_id: int) -> int:
        if self._state != GameState.FINISH:
            return 0
        if player_id not in self._selected_scoring_methods:
            return 0

        # Use the selected scoring method for this player
        return self._selected_scoring_methods[player_id].calculate_score()

    def get_current_player(self) -> int:
        return self._current_player

    def get_state(self) -> GameState:
        return self._state

    def get_turn_number(self) -> int:
        return self._turn_number

    def state(self) -> str:
        state: Any = {
            "current_state": self._state.name,
            "current_player": self._current_player,
            "turn_number": self._turn_number,
            "num_players": self._num_players
        }
        return json.dumps(state)

    def _validate_player_turn(self, player_id: int) -> bool:
        if player_id < 0 or player_id >= self._num_players:
            return False
        return player_id == self._current_player

    def _next_player(self) -> None:
        self._current_player = (self._current_player + 1) % self._num_players

    def _parse_card_source(self, source: CardSource) -> tuple[str | None, int | None]:
        mapping = {
            CardSource.DISPLAY_LEVEL_I_0: ("level_i", 0),
            CardSource.DISPLAY_LEVEL_I_1: ("level_i", 1),
            CardSource.DISPLAY_LEVEL_I_2: ("level_i", 2),
            CardSource.DISPLAY_LEVEL_I_3: ("level_i", 3),
            CardSource.DISPLAY_LEVEL_II_0: ("level_ii", 0),
            CardSource.DISPLAY_LEVEL_II_1: ("level_ii", 1),
            CardSource.DISPLAY_LEVEL_II_2: ("level_ii", 2),
            CardSource.DISPLAY_LEVEL_II_3: ("level_ii", 3),
            CardSource.DECK_LEVEL_I: ("level_i", None),
            CardSource.DECK_LEVEL_II: ("level_ii", None),
        }
        return mapping.get(source, (None, None))
