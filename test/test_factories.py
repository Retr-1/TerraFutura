import pytest
import json
from typing import Any
from src.factories import CardFactory, EffectFactory, PileFactory
from src.simple_types import Resource
from src.effect import TransformationFixed, ArbitraryBasic, EffectOr


class TestCardFactory:
    def test_create_card_from_dict_minimal(self) -> None:
        data = {"has_pollution_space": False}
        card = CardFactory.create_card_from_dict(data)

        assert card is not None
        assert card.is_active()

    def test_create_card_with_pollution_space(self) -> None:
        data = {"has_pollution_space": True}
        card = CardFactory.create_card_from_dict(data)

        assert card.can_push_pollution_to_space()

    def test_create_card_with_resources(self) -> None:
        data = {
            "has_pollution_space": False,
            "resources": {
                "YELLOW": 2,
                "RED": 1,
                "GOODS": 3
            }
        }
        card = CardFactory.create_card_from_dict(data)

        assert card.can_get_resources(
            [Resource.YELLOW, Resource.YELLOW])
        assert card.can_get_resources([Resource.RED])
        assert card.can_get_resources(
            [Resource.GOODS, Resource.GOODS, Resource.GOODS])

    def test_create_card_from_json(self) -> None:
        json_str = '{"has_pollution_space": true, "resources": {"YELLOW": 1}}'
        card = CardFactory.create_card_from_json(json_str)

        assert card.can_push_pollution_to_space()
        assert card.can_get_resources([Resource.YELLOW])

    def test_create_starting_card(self) -> None:
        card = CardFactory.create_starting_card()
        assert card is not None
        assert card.is_active()

    def test_create_level_i_card(self) -> None:
        card = CardFactory.create_level_i_card(0)
        assert card is not None

    def test_create_level_ii_card(self) -> None:
        card = CardFactory.create_level_ii_card(0)
        assert card is not None

    def test_create_card_with_effects(self) -> None:
        data = {
            "has_pollution_space": True,
            "upper_effect": {
                "type": "ArbitraryBasic"
            },
            "lower_effect": {
                "type": "TransformationFixed",
                "from": ["YELLOW"],
                "to": ["GOODS"],
                "pollution": 0
            }
        }
        card = CardFactory.create_card_from_dict(data)

        assert card.get_upper_effect() is not None
        assert card.get_lower_effect() is not None
        assert card.check_upper([], [Resource.YELLOW], 0)
        assert card.check_lower([Resource.YELLOW], [Resource.GOODS], 0)


class TestEffectFactory:
    def test_create_transformation_fixed(self) -> None:
        data = {
            "type": "TransformationFixed",
            "from": ["YELLOW", "RED"],
            "to": ["GOODS"],
            "pollution": 1
        }
        effect = EffectFactory.create_effect_from_dict(data)

        assert isinstance(effect, TransformationFixed)
        assert effect.check_input(
            [Resource.YELLOW, Resource.RED],
            [Resource.GOODS],
            1
        )

    def test_create_arbitrary_basic(self) -> None:
        data = {"type": "ArbitraryBasic"}
        effect = EffectFactory.create_effect_from_dict(data)

        assert isinstance(effect, ArbitraryBasic)
        assert effect.check_input([], [Resource.YELLOW], 0)

    def test_create_effect_or(self) -> None:
        data = {
            "type": "EffectOr",
            "upper": {
                "type": "ArbitraryBasic"
            },
            "lower": {
                "type": "TransformationFixed",
                "from": ["YELLOW"],
                "to": ["GOODS"],
                "pollution": 0
            }
        }
        effect = EffectFactory.create_effect_from_dict(data)

        assert isinstance(effect, EffectOr)
        assert effect.check_input([], [Resource.YELLOW], 0)
        assert effect.check_input(
            [Resource.YELLOW], [Resource.GOODS], 0)

    def test_create_nested_effect_or(self) -> None:
        data = {
            "type": "EffectOr",
            "upper": {
                "type": "TransformationFixed",
                "from": ["YELLOW"],
                "to": ["GOODS"],
                "pollution": 0
            },
            "lower": {
                "type": "EffectOr",
                "upper": {"type": "ArbitraryBasic"},
                "lower": {
                    "type": "TransformationFixed",
                    "from": ["RED"],
                    "to": ["FOOD"],
                    "pollution": 0
                }
            }
        }
        effect = EffectFactory.create_effect_from_dict(data)

        assert effect.check_input(
            [Resource.YELLOW], [Resource.GOODS], 0)
        assert effect.check_input([], [Resource.GREEN], 0)
        assert effect.check_input([Resource.RED], [Resource.FOOD], 0)

    def test_invalid_effect_type_raises_error(self) -> None:
        data = {"type": "InvalidType"}
        with pytest.raises(ValueError):
            EffectFactory.create_effect_from_dict(data)


class TestPileFactory:
    def test_create_pile_from_cards(self) -> None:
        visible = [CardFactory.create_starting_card() for _ in range(4)]
        hidden = [CardFactory.create_starting_card() for _ in range(5)]

        pile = PileFactory.create_pile_from_cards(
            visible, hidden, random_seed=42)

        assert len(pile.visible_cards()) == 4
        assert pile.hidden_count() == 5

    def test_create_level_i_pile(self) -> None:
        pile = PileFactory.create_level_i_pile(4, 10, random_seed=42)

        assert len(pile.visible_cards()) == 4
        assert pile.hidden_count() == 10

    def test_create_level_ii_pile(self) -> None:
        pile = PileFactory.create_level_ii_pile(4, 10, random_seed=42)

        assert len(pile.visible_cards()) == 4
        assert pile.hidden_count() == 10

    def test_create_level_i_pile_with_defaults(self) -> None:
        pile = PileFactory.create_level_i_pile(random_seed=42)

        assert len(pile.visible_cards()) == 4
        assert pile.hidden_count() == 23

    def test_create_level_ii_pile_with_defaults(self) -> None:
        pile = PileFactory.create_level_ii_pile(random_seed=42)

        assert len(pile.visible_cards()) == 4
        assert pile.hidden_count() == 24
