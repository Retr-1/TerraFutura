import json
from typing import Any

import pytest

from src.card import Card
from src.simple_types import Resource
from src.effect import TransformationFixed, ArbitraryBasic


class TestCard:
    def test_new_card_has_no_resources(self) -> None:
        card = Card()
        assert not card.can_get_resources([Resource.YELLOW])
        assert card.is_active()

    def test_add_resource_makes_it_available(self) -> None:
        card = Card()
        card.add_resource(Resource.YELLOW, 2)
        assert card.can_get_resources([Resource.YELLOW])
        assert card.can_get_resources(
            [Resource.YELLOW, Resource.YELLOW])
        assert not card.can_get_resources(
            [Resource.YELLOW, Resource.YELLOW, Resource.YELLOW])

    def test_pull_resources_removes_them(self) -> None:
        card = Card()
        card.add_resource(Resource.YELLOW, 2)
        card.add_resource(Resource.RED, 1)

        assert card.can_get_resources(
            [Resource.YELLOW, Resource.RED])
        card.pull_resources([Resource.YELLOW, Resource.RED])

        assert card.can_get_resources([Resource.YELLOW])
        assert not card.can_get_resources([Resource.RED])

    def test_cannot_pull_resources_not_present(self) -> None:
        card = Card()
        card.add_resource(Resource.YELLOW, 1)

        with pytest.raises(AssertionError):
            card.pull_resources([Resource.RED])

    def test_card_without_pollution_space_can_only_push_to_center(self) -> None:
        card = Card(has_pollution_space=False)

        assert not card.can_push_pollution_to_space()
        assert card.can_push_pollution_to_center()

    def test_card_with_pollution_space_can_push_to_space_then_center(self) -> None:
        card = Card(has_pollution_space=True)

        assert card.can_push_pollution_to_space()
        assert card.can_push_pollution_to_center()

        card.push_pollution_to_space()
        assert not card.can_push_pollution_to_space()
        assert card.can_push_pollution_to_center()
        assert card.is_active()

    def test_pollution_in_center_deactivates_card(self) -> None:
        card = Card()
        card.add_resource(Resource.YELLOW, 1)

        assert card.is_active()
        card.push_pollution_to_center()
        assert not card.is_active()

    def test_pollution_in_space_does_not_deactivate_card(self) -> None:
        card = Card(has_pollution_space=True)
        card.push_pollution_to_space()
        assert card.is_active()

    def test_state_returns_valid_json(self) -> None:
        card = Card(has_pollution_space=True)
        card.add_resource(Resource.YELLOW, 2)
        card.add_resource(Resource.GOODS, 1)
        card.push_pollution_to_space()

        state_str = card.state()
        state: Any = json.loads(state_str)

        assert state["has_pollution_space"] is True
        assert state["pollution_in_space"] is True
        assert state["pollution_in_center"] is False
        assert state["is_active"] is True
        assert state["resources"]["YELLOW"] == 2
        assert state["resources"]["GOODS"] == 1

    def test_mixed_resources_check(self) -> None:
        card = Card()
        card.add_resource(Resource.YELLOW, 1)
        card.add_resource(Resource.RED, 2)
        card.add_resource(Resource.GOODS, 1)

        assert card.can_get_resources(
            [Resource.YELLOW, Resource.RED, Resource.GOODS])
        assert card.can_get_resources([Resource.RED, Resource.RED])
        assert not card.can_get_resources(
            [Resource.RED, Resource.RED, Resource.RED])

    def test_card_with_no_effects(self) -> None:
        card = Card()

        assert not card.check_lower([], [Resource.YELLOW], 0)
        assert not card.check_upper([], [Resource.YELLOW], 0)
        assert not card.has_assistance()

    def test_card_with_lower_effect(self) -> None:
        effect = TransformationFixed([Resource.YELLOW], [Resource.GOODS])
        card = Card(lower_effect=effect)

        assert card.check_lower([Resource.YELLOW], [Resource.GOODS], 0)
        assert not card.check_lower([Resource.RED], [Resource.FOOD], 0)
        assert not card.has_assistance()
        assert card.get_lower_effect() is not None
        assert card.get_upper_effect() is None

    def test_card_with_upper_effect(self) -> None:
        effect = ArbitraryBasic()
        card = Card(upper_effect=effect)

        assert card.check_upper([], [Resource.YELLOW], 0)
        assert not card.check_upper([Resource.YELLOW], [Resource.GOODS], 0)
        assert card.get_upper_effect() is not None
        assert card.get_lower_effect() is None

    def test_card_with_both_effects(self) -> None:
        upper = ArbitraryBasic()
        lower = TransformationFixed([Resource.YELLOW], [Resource.GOODS])
        card = Card(upper_effect=upper, lower_effect=lower)

        assert card.check_upper([], [Resource.RED], 0)
        assert card.check_lower([Resource.YELLOW], [Resource.GOODS], 0)
        assert card.get_upper_effect() is not None
        assert card.get_lower_effect() is not None

    def test_has_assistance_false_by_default(self) -> None:
        effect = TransformationFixed([Resource.YELLOW], [Resource.GOODS])
        card = Card(lower_effect=effect)

        assert not card.has_assistance()

    def test_state_includes_effect_information(self) -> None:
        upper = ArbitraryBasic()
        lower = TransformationFixed([Resource.YELLOW], [Resource.GOODS])
        card = Card(has_pollution_space=True,
                    upper_effect=upper, lower_effect=lower)

        state_str = card.state()
        state: Any = json.loads(state_str)

        assert state["has_upper_effect"]
        assert state["has_lower_effect"]
        assert not state["has_assistance"]
