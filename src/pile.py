from __future__ import annotations
import json
import random
from typing import Any, Optional
from src.card import Card


class Pile:
    _visible_cards: list[Card]
    _hidden_cards: list[Card]
    _discard: list[Card]
    _random: random.Random

    def __init__(
        self,
        visible_cards: list[Card],
        hidden_cards: list[Card],
        random_seed: Optional[int] = None
    ) -> None:
        assert len(visible_cards) == 4
        self._visible_cards = visible_cards.copy()
        self._hidden_cards = hidden_cards.copy()
        self._discard = []
        self._random = random.Random(random_seed)

    def take_card(self, index: int) -> Card:
        assert 0 <= index < 4
        card = self._visible_cards[index]
        self._refill_at_index(index)
        return card

    def take_from_deck(self) -> Card:
        assert len(self._hidden_cards) > 0
        card = self._hidden_cards.pop(0)
        return card

    def discard_oldest(self) -> None:
        # Oldest card is at index 3 (farthest from deck)
        assert self.can_discard_oldest()
        oldest = self._visible_cards.pop(3)
        self._discard.append(oldest)
        # Now we have 3 cards, slide them right and add new card at position 0
        self._visible_cards.insert(0, self._draw_hidden())

    def can_discard_oldest(self) -> bool:
        # Need at least 1 card to replace the discarded one
        return len(self._hidden_cards) > 0 or len(self._discard) > 0

    def visible_cards(self) -> list[Card]:
        return self._visible_cards.copy()

    def hidden_count(self) -> int:
        return len(self._hidden_cards)

    def state(self) -> str:
        state: Any = {
            "visible_count": len(self._visible_cards),
            "hidden_count": len(self._hidden_cards),
            "discard_count": len(self._discard)
        }
        return json.dumps(state)

    def _refill_at_index(self, index: int) -> None:
        # Remove card at index
        self._visible_cards.pop(index)
        # Add new card at the beginning (index 0 = newest)
        # Try to draw if we have hidden cards OR discard pile (which will be reshuffled)
        if len(self._hidden_cards) > 0 or len(self._discard) > 0:
            self._visible_cards.insert(0, self._draw_hidden())

    def _draw_hidden(self) -> Card:
        if len(self._hidden_cards) == 0:
            # Reshuffle discard pile
            self._hidden_cards = self._discard.copy()
            self._discard = []
            self._random.shuffle(self._hidden_cards)

        assert len(self._hidden_cards) > 0
        return self._hidden_cards.pop(0)
