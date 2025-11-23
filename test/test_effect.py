import json
from typing import Any
from src.effect import Effect, TransformationFixed, ArbitraryBasic, EffectOr
from src.simple_types import Resource


class TestTransformationFixed:
    def test_simple_transformation_validates_correctly(self) -> None:
        # 2 Yellow -> 1 Goods
        effect = TransformationFixed(
            [Resource.YELLOW, Resource.YELLOW],
            [Resource.GOODS],
            pollution=0
        )

        assert effect.check_input(
            [Resource.YELLOW, Resource.YELLOW],
            [Resource.GOODS],
            0
        )

    def test_transformation_with_pollution(self) -> None:
        # 1 Red -> 1 Food + pollution
        effect = TransformationFixed(
            [Resource.RED],
            [Resource.FOOD],
            pollution=1
        )

        assert effect.check_input(
            [Resource.RED],
            [Resource.FOOD],
            1
        )
        assert not effect.check_input(
            [Resource.RED],
            [Resource.FOOD],
            0
        )

    def test_wrong_inputs_rejected(self) -> None:
        effect = TransformationFixed(
            [Resource.YELLOW, Resource.RED],
            [Resource.GOODS],
            pollution=0
        )

        assert not effect.check_input(
            [Resource.YELLOW, Resource.YELLOW],
            [Resource.GOODS],
            0
        )

    def test_wrong_outputs_rejected(self) -> None:
        effect = TransformationFixed(
            [Resource.YELLOW],
            [Resource.GOODS],
            pollution=0
        )

        assert not effect.check_input(
            [Resource.YELLOW],
            [Resource.FOOD],
            0
        )

    def test_order_doesnt_matter(self) -> None:
        effect = TransformationFixed(
            [Resource.YELLOW, Resource.RED, Resource.GREEN],
            [Resource.GOODS, Resource.FOOD],
            pollution=0
        )

        assert effect.check_input(
            [Resource.RED, Resource.GREEN, Resource.YELLOW],
            [Resource.FOOD, Resource.GOODS],
            0
        )

    def test_transformation_has_no_assistance(self) -> None:
        effect = TransformationFixed([Resource.YELLOW], [Resource.GOODS])
        assert not effect.has_assistance()

    def test_state_returns_valid_json(self) -> None:
        effect = TransformationFixed(
            [Resource.YELLOW, Resource.RED],
            [Resource.GOODS],
            pollution=1
        )
        state_str = effect.state()
        state: Any = json.loads(state_str)

        assert state["type"] == "TransformationFixed"
        assert "YELLOW" in state["from"]
        assert "RED" in state["from"]
        assert "GOODS" in state["to"]
        assert state["pollution"] == 1


class TestArbitraryBasic:
    def test_can_produce_yellow(self) -> None:
        effect = ArbitraryBasic()
        assert effect.check_input([], [Resource.YELLOW], 0)

    def test_can_produce_red(self) -> None:
        effect = ArbitraryBasic()
        assert effect.check_input([], [Resource.RED], 0)

    def test_can_produce_green(self) -> None:
        effect = ArbitraryBasic()
        assert effect.check_input([], [Resource.GREEN], 0)

    def test_can_produce_money(self) -> None:
        effect = ArbitraryBasic()
        assert effect.check_input([], [Resource.MONEY], 0)

    def test_cannot_produce_goods(self) -> None:
        effect = ArbitraryBasic()
        assert not effect.check_input([], [Resource.GOODS], 0)

    def test_cannot_produce_food(self) -> None:
        effect = ArbitraryBasic()
        assert not effect.check_input([], [Resource.FOOD], 0)

    def test_cannot_produce_construction(self) -> None:
        effect = ArbitraryBasic()
        assert not effect.check_input([], [Resource.CONSTRUCTION], 0)

    def test_cannot_produce_multiple_resources(self) -> None:
        effect = ArbitraryBasic()
        assert not effect.check_input(
            [], [Resource.YELLOW, Resource.RED], 0)

    def test_requires_no_inputs(self) -> None:
        effect = ArbitraryBasic()
        assert not effect.check_input(
            [Resource.YELLOW], [Resource.RED], 0)

    def test_produces_no_pollution(self) -> None:
        effect = ArbitraryBasic()
        assert not effect.check_input([], [Resource.YELLOW], 1)

    def test_arbitrary_has_no_assistance(self) -> None:
        effect = ArbitraryBasic()
        assert not effect.has_assistance()

    def test_state_returns_valid_json(self) -> None:
        effect = ArbitraryBasic()
        state_str = effect.state()
        state: Any = json.loads(state_str)

        assert state["type"] == "ArbitraryBasic"
        assert len(state["options"]) == 4


class TestEffectOr:
    def test_accepts_upper_effect(self) -> None:
        upper = TransformationFixed([Resource.YELLOW], [Resource.GOODS])
        lower = TransformationFixed([Resource.RED], [Resource.FOOD])
        effect_or = EffectOr(upper, lower)

        assert effect_or.check_input(
            [Resource.YELLOW], [Resource.GOODS], 0)

    def test_accepts_lower_effect(self) -> None:
        upper = TransformationFixed([Resource.YELLOW], [Resource.GOODS])
        lower = TransformationFixed([Resource.RED], [Resource.FOOD])
        effect_or = EffectOr(upper, lower)

        assert effect_or.check_input(
            [Resource.RED], [Resource.FOOD], 0)

    def test_rejects_invalid_effect(self) -> None:
        upper = TransformationFixed([Resource.YELLOW], [Resource.GOODS])
        lower = TransformationFixed([Resource.RED], [Resource.FOOD])
        effect_or = EffectOr(upper, lower)

        assert not effect_or.check_input(
            [Resource.GREEN], [Resource.CONSTRUCTION], 0)

    def test_composite_with_arbitrary(self) -> None:
        upper = ArbitraryBasic()
        lower = TransformationFixed([Resource.YELLOW], [Resource.GOODS])
        effect_or = EffectOr(upper, lower)

        assert effect_or.check_input([], [Resource.YELLOW], 0)
        assert effect_or.check_input(
            [Resource.YELLOW], [Resource.GOODS], 0)

    def test_nested_effect_or(self) -> None:
        option1 = TransformationFixed([Resource.YELLOW], [Resource.GOODS])
        option2 = TransformationFixed([Resource.RED], [Resource.FOOD])
        option3 = TransformationFixed(
            [Resource.GREEN], [Resource.CONSTRUCTION])

        lower_or = EffectOr(option2, option3)
        top_or = EffectOr(option1, lower_or)

        assert top_or.check_input(
            [Resource.YELLOW], [Resource.GOODS], 0)
        assert top_or.check_input([Resource.RED], [Resource.FOOD], 0)
        assert top_or.check_input(
            [Resource.GREEN], [Resource.CONSTRUCTION], 0)

    def test_effect_or_has_no_assistance(self) -> None:
        upper = TransformationFixed([Resource.YELLOW], [Resource.GOODS])
        lower = TransformationFixed([Resource.RED], [Resource.FOOD])
        effect_or = EffectOr(upper, lower)

        assert not effect_or.has_assistance()

    def test_state_returns_valid_json(self) -> None:
        upper = TransformationFixed([Resource.YELLOW], [Resource.GOODS])
        lower = ArbitraryBasic()
        effect_or = EffectOr(upper, lower)

        state_str = effect_or.state()
        state: Any = json.loads(state_str)

        assert state["type"] == "EffectOr"
        assert state["upper"]["type"] == "TransformationFixed"
        assert state["lower"]["type"] == "ArbitraryBasic"
