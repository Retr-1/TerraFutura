from __future__ import annotations
from abc import ABC, abstractmethod
from src.simple_types import GridPosition, CardSource


class TerraFuturaInterface(ABC):
    @abstractmethod
    def take_card(
        self,
        player_id: int,
        source: CardSource,
        destination: GridPosition
    ) -> bool:
        pass

    @abstractmethod
    def discard_last_card_from_deck(self, player_id: int, deck: str) -> bool:
        pass

    @abstractmethod
    def activate_card(self, player_id: int, card: GridPosition) -> bool:
        pass

    @abstractmethod
    def end_turn(self, player_id: int) -> bool:
        pass

    @abstractmethod
    def set_activation_pattern(self, player_id: int, pattern_index: int) -> bool:
        pass

    @abstractmethod
    def select_reward(self, player_id: int, resource: str) -> bool:
        pass

    @abstractmethod
    def set_scoring(self, player_id: int, scoring_index: int) -> bool:
        pass

    @abstractmethod
    def get_score(self, player_id: int) -> int:
        pass

    @abstractmethod
    def get_current_player(self) -> int:
        pass

    @abstractmethod
    def state(self) -> str:
        pass
