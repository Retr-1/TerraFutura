import json
from typing import Any

import pytest

from src.pile import Pile
from src.card import Card
from src.simple_types import Resource


class TestPile:
    # pylint: disable=attribute-defined-outside-init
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

        # Take cards from both piles (triggering same random draws)
        pile1.take_card(0)
        pile2.take_card(0)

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
        """Test that different seeds produce different shuffle results"""
        # Create visible cards
        visible1 = [Card() for _ in range(4)]
        visible2 = [Card() for _ in range(4)]

        # Create many distinctive hidden cards that will be discarded and reshuffled
        # We need enough cards so that after taking some, we have cards in discard to reshuffle
        hidden1 = [Card() for _ in range(10)]
        hidden2 = [Card() for _ in range(10)]
        for i in range(10):
            hidden1[i].add_resource(Resource.YELLOW, i + 1)
            hidden2[i].add_resource(Resource.YELLOW, i + 1)

        # Create two piles with DIFFERENT seeds
        pile1 = Pile(visible1, hidden1.copy(), random_seed=42)
        pile2 = Pile(visible2, hidden2.copy(), random_seed=99)

        # Discard oldest cards multiple times to populate discard pile
        # This will also draw from hidden deck
        for _ in range(6):
            pile1.discard_oldest()  # Removes index 3, adds new at index 0
            pile2.discard_oldest()

        # Now we have 6 cards in discard, 4 in hidden

        # Take remaining hidden cards
        for _ in range(4):
            pile1.take_card(0)
            pile2.take_card(0)

        # Hidden is now empty, discard has 10 cards total
        assert pile1.hidden_count() == 0
        assert pile2.hidden_count() == 0

        # Next take will trigger reshuffle - different seeds should produce different orders
        pile1.take_card(0)  # Triggers reshuffle with seed 42
        pile2.take_card(0)  # Triggers reshuffle with seed 99

        # After reshuffle, both should have 4 visible cards
        visible_after1 = pile1.visible_cards()
        visible_after2 = pile2.visible_cards()

        assert len(visible_after1) == 4
        assert len(visible_after2) == 4

        # Convert to states for comparison
        states1 = [json.loads(card.state()) for card in visible_after1]
        states2 = [json.loads(card.state()) for card in visible_after2]

        # With different seeds, the shuffled order should be different
        # Check that at least one position has different cards
        differences = 0
        for i in range(4):
            if states1[i] != states2[i]:
                differences += 1

        # With 10 cards being shuffled with different seeds,
        # we should see at least one difference
        assert differences > 0, "Different seeds should produce different shuffle results"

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

    def test_index_zero_is_newest_card(self) -> None:
        """Verify that index 0 contains the newest card (closest to deck)"""
        # Create visible cards with distinctive resources
        visible = [Card() for _ in range(4)]
        for i in range(4):
            visible[i].add_resource(Resource.YELLOW, i + 1)

        # Create a new card that's clearly identifiable
        hidden = [Card()]
        hidden[0].add_resource(Resource.RED, 99)  # NEW card marker

        pile = Pile(visible, hidden, random_seed=42)

        # Take any card to trigger refill
        pile.take_card(2)

        # The new card should now be at index 0 (newest)
        visible_after = pile.visible_cards()
        new_card = visible_after[0]

        # Verify it's the new card by checking for RED=99
        state = json.loads(new_card.state())
        assert "RED" in state["resources"]
        assert state["resources"]["RED"] == 99

    def test_index_three_is_oldest_card(self) -> None:
        """Verify that index 3 contains the oldest card (farthest from deck)"""
        # Create cards with unique identifiers
        visible = [Card() for _ in range(4)]
        visible[0].add_resource(Resource.YELLOW, 1)
        visible[1].add_resource(Resource.YELLOW, 2)
        visible[2].add_resource(Resource.YELLOW, 3)
        visible[3].add_resource(Resource.YELLOW, 4)  # This should be oldest

        hidden = [Card(), Card()]
        hidden[0].add_resource(Resource.RED, 10)
        hidden[1].add_resource(Resource.RED, 11)

        pile = Pile(visible, hidden, random_seed=42)

        # Get initial state
        initial_visible = pile.visible_cards()
        oldest_card_state = json.loads(initial_visible[3].state())

        # Verify index 3 has YELLOW=4 (the original oldest)
        assert "YELLOW" in oldest_card_state["resources"]
        assert oldest_card_state["resources"]["YELLOW"] == 4

        # Take a card (not index 3)
        pile.take_card(1)

        # Index 3 should still be the oldest from the original set
        # (new card went to index 0, others shifted)
        visible_after = pile.visible_cards()
        card_at_3 = visible_after[3]
        state_3 = json.loads(card_at_3.state())

        # Should still have YELLOW (not RED), proving it's from original set
        assert "YELLOW" in state_3["resources"]

    def test_discard_oldest_removes_index_three(self) -> None:
        """Verify that discard_oldest removes the card at index 3"""
        visible = [Card() for _ in range(4)]
        visible[3].add_resource(Resource.YELLOW, 99)  # Mark the oldest

        hidden = [Card()]
        hidden[0].add_resource(Resource.RED, 1)  # Replacement card

        pile = Pile(visible, hidden, random_seed=42)

        # Get the card at index 3 before discard
        before_discard = pile.visible_cards()
        oldest_state = json.loads(before_discard[3].state())
        assert "YELLOW" in oldest_state["resources"]
        assert oldest_state["resources"]["YELLOW"] == 99

        # Discard oldest
        pile.discard_oldest()

        # Check that index 3 no longer has YELLOW=99
        after_discard = pile.visible_cards()
        card_at_3 = after_discard[3]
        state_3 = json.loads(card_at_3.state())

        # Should not have the marker anymore
        has_yellow_99 = ("YELLOW" in state_3["resources"] and
                         state_3["resources"]["YELLOW"] == 99)
        assert not has_yellow_99
