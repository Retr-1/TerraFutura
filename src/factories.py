from __future__ import annotations
import json
from typing import Any
from src.card import Card
from src.effect import Effect, TransformationFixed, ArbitraryBasic, EffectOr
from src.simple_types import Resource
from src.pile import Pile


class CardFactory:
    @staticmethod
    def create_card_from_dict(data: dict[str, Any]) -> Card:
        """
        Create a Card from dictionary data.
        Expected format:
        {
            "has_pollution_space": bool,
            "resources": {"YELLOW": 2, "RED": 1, ...},  # optional
            "upper_effect": {...},  # optional, effect definition
            "lower_effect": {...}   # optional, effect definition
        }
        """
        has_pollution_space = data.get("has_pollution_space", False)

        # Create effects if specified
        upper_effect = None
        lower_effect = None

        if "upper_effect" in data:
            upper_data: dict[str, Any] = data["upper_effect"]
            upper_effect = EffectFactory.create_effect_from_dict(upper_data)

        if "lower_effect" in data:
            lower_data: dict[str, Any] = data["lower_effect"]
            lower_effect = EffectFactory.create_effect_from_dict(lower_data)

        card = Card(
            has_pollution_space=has_pollution_space,
            upper_effect=upper_effect,
            lower_effect=lower_effect
        )

        # Add initial resources if specified
        resources: dict[str, int] = data.get("resources", {})
        for resource_name, count in resources.items():
            resource = Resource[resource_name]
            card.add_resource(resource, count)

        return card

    @staticmethod
    def create_card_from_json(json_str: str) -> Card:
        """Create a Card from JSON string."""
        data: Any = json.loads(json_str)
        return CardFactory.create_card_from_dict(data)

    @staticmethod
    def create_starting_card() -> Card:
        """Create a starting card with standard configuration."""
        card = Card(has_pollution_space=False)
        return card

    @staticmethod
    def create_level_i_card(card_id: int) -> Card:
        """Create a Level I card by ID (placeholder - would load from data)."""
        # For now, create simple cards
        card = Card(has_pollution_space=card_id % 2 == 0)
        return card

    @staticmethod
    def create_level_ii_card(card_id: int) -> Card:
        """Create a Level II card by ID (placeholder - would load from data)."""
        card = Card(has_pollution_space=card_id % 3 == 0)
        return card


class EffectFactory:
    @staticmethod
    def create_effect_from_dict(data: dict[str, Any]) -> Effect:
        """
        Create an Effect from dictionary data.
        Expected format:
        {
            "type": "TransformationFixed" | "ArbitraryBasic" | "EffectOr",
            "from": ["YELLOW", "RED"],  # for TransformationFixed
            "to": ["GOODS"],             # for TransformationFixed
            "pollution": 0,              # for TransformationFixed
            "upper": {...},              # for EffectOr
            "lower": {...}               # for EffectOr
        }
        """
        effect_type = data.get("type", "")

        if effect_type == "TransformationFixed":
            from_resources = [Resource[name] for name in data.get("from", [])]
            to_resources = [Resource[name] for name in data.get("to", [])]
            pollution = data.get("pollution", 0)
            return TransformationFixed(from_resources, to_resources, pollution)

        if effect_type == "ArbitraryBasic":
            return ArbitraryBasic()

        if effect_type == "EffectOr":
            upper_data: dict[str, Any] = data.get("upper", {})
            lower_data: dict[str, Any] = data.get("lower", {})
            upper = EffectFactory.create_effect_from_dict(upper_data)
            lower = EffectFactory.create_effect_from_dict(lower_data)
            return EffectOr(upper, lower)

        raise ValueError(f"Unknown effect type: {effect_type}")


class PileFactory:
    @staticmethod
    def create_pile_from_cards(
        visible_cards: list[Card],
        hidden_cards: list[Card],
        random_seed: int | None = None
    ) -> Pile:
        """Create a Pile from card lists."""
        return Pile(visible_cards, hidden_cards, random_seed)

    @staticmethod
    def create_level_i_pile(
        num_visible: int = 4,
        num_hidden: int = 23,
        random_seed: int | None = None
    ) -> Pile:
        """Create Level I pile with specified number of cards."""
        visible = [CardFactory.create_level_i_card(
            i) for i in range(num_visible)]
        hidden = [CardFactory.create_level_i_card(
            i + num_visible) for i in range(num_hidden)]
        return Pile(visible, hidden, random_seed)

    @staticmethod
    def create_level_ii_pile(
        num_visible: int = 4,
        num_hidden: int = 24,
        random_seed: int | None = None
    ) -> Pile:
        """Create Level II pile with specified number of cards."""
        visible = [CardFactory.create_level_ii_card(
            i) for i in range(num_visible)]
        hidden = [CardFactory.create_level_ii_card(
            i + num_visible) for i in range(num_hidden)]
        return Pile(visible, hidden, random_seed)
