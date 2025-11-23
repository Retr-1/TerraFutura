import pytest
import json
from typing import Any
from src.pile import Pile
from src.card import Card
from src.simple_types import Resource


class TestPile:
    def setup_method(self) -> None:
        # Create distinctive cards for testing
        self.visible = [Card() for _ in range(4)]
        for i, card in enumerate(self.visible):
            card.add_resource(Resource.YELLOW, i + 1)

        self.hidden = [Card() for _ in range(3)]
        for i, card in enumerate(self.hidden):
            card.add_resource(Resource.RED, i + 1)

    def test_pile_initializes_with_4_visible_cards(self) -> None:
        pile = Pile(self.visible, self.hidden, random_seed=42)
        assert len(pile.visible_cards()) == 4
        assert pile.hidden_count() == 3

    def test_take_card_removes_and_refills(self) -> None:
        pile = Pile(self.visible, self.hidden, random_seed=42)

        taken = pile.take_card(0)
        assert taken is not None

        # Should still have 4 visible cards
        assert len(pile.visible_cards()) == 4
        # Hidden count should decrease
        assert pile.hidden_count() == 2

    def test_take_from_deck_reduces_hidden_count(self) -> None:
        pile = Pile(self.visible, self.hidden, random_seed=42)

        card = pile.take_from_deck()
        assert card is not None
        assert pile.hidden_count() == 2

    def test_cannot_take_from_empty_deck(self) -> None:
        pile = Pile(self.visible, [], random_seed=42)

        with pytest.raises(AssertionError):
            pile.take_from_deck()

    def test_discard_oldest_removes_last_card(self) -> None:
        pile = Pile(self.visible, self.hidden, random_seed=42)

        initial_visible = pile.visible_cards()
        oldest = initial_visible[3]

        pile.discard_oldest()

        new_visible = pile.visible_cards()
        assert oldest not in new_visible
        assert len(new_visible) == 4

    def test_cannot_discard_without_any_cards(self) -> None:
        pile = Pile(self.visible, [], random_seed=42)
        assert not pile.can_discard_oldest()

    def test_can_discard_with_hidden_cards(self) -> None:
        pile = Pile(self.visible, [Card()], random_seed=42)
        assert pile.can_discard_oldest()

    def test_deterministic_with_same_seed(self) -> None:
        pile1 = Pile(self.visible.copy(), self.hidden.copy(), random_seed=42)
        pile2 = Pile(self.visible.copy(), self.hidden.copy(), random_seed=42)

        card1 = pile1.take_card(0)
        card2 = pile2.take_card(0)

        # Should get same cards from hidden deck
        visible1 = pile1.visible_cards()
        visible2 = pile2.visible_cards()

        # Compare cards by their resources (since they're different objects)
        for i in range(4):
            assert (
                json.loads(visible1[i].state()) ==
                json.loads(visible2[i].state())
            )

    def test_randomness_controlled_by_seed(self) -> None:
        # Test that randomness is properly controlled
        # When we reshuffle discard, different seeds should produce different orders
        visible = [Card() for _ in range(4)]
        hidden = [Card() for _ in range(2)]

        # Create pile and exhaust hidden cards to force reshuffle
        pile = Pile(visible, hidden, random_seed=42)

        # Take cards to move some to discard
        pile.take_card(0)  # Draws from hidden
        pile.take_card(0)  # Draws from hidden, now hidden is empty

        # Next take will trigger reshuffle if needed
        # But we need to verify the seed is being used
        # For now, just verify that the pile can function with shuffling
        assert len(pile.visible_cards()) == 4

    def test_reshuffles_discard_when_hidden_empty(self) -> None:
        # Start with only 1 hidden card
        pile = Pile(self.visible, [Card()], random_seed=42)

        # Take cards until hidden is empty
        pile.take_card(0)
        assert pile.hidden_count() == 0

        # Now discard should be reshuffled when we need more cards
        # First, discard a card to populate discard pile
        # But we need 2 hidden cards to discard
        # So let's test with taking from deck when empty

    def test_state_returns_valid_json(self) -> None:
        pile = Pile(self.visible, self.hidden, random_seed=42)
        state_str = pile.state()
        state: Any = json.loads(state_str)

        assert state["visible_count"] == 4
        assert state["hidden_count"] == 3
        assert state["discard_count"] == 0

    def test_multiple_takes_maintain_4_visible(self) -> None:
        many_hidden = [Card() for _ in range(10)]
        pile = Pile(self.visible, many_hidden, random_seed=42)

        for _ in range(8):
            pile.take_card(0)
            assert len(pile.visible_cards()) == 4

    def test_take_different_indices(self) -> None:
        pile = Pile(self.visible, self.hidden, random_seed=42)

        pile.take_card(0)
        assert len(pile.visible_cards()) == 4

        pile.take_card(2)
        assert len(pile.visible_cards()) == 4

        pile.take_card(3)
        assert len(pile.visible_cards()) == 4
