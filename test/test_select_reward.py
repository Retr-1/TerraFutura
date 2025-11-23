import json
from typing import Any

import pytest

from src.select_reward import SelectReward
from src.simple_types import Resource


class TestSelectReward:
    """
    Solitary unit tests for SelectReward.
    These tests use NO external dependencies - SelectReward is tested in complete isolation.
    """

    def test_creates_with_player_and_available_resources(self) -> None:
        select_reward = SelectReward(1, [Resource.YELLOW, Resource.RED])

        assert select_reward.get_player_id() == 1
        assert not select_reward.is_selected()
        assert select_reward.get_selected_resource() is None

    def test_correct_player_can_select(self) -> None:
        select_reward = SelectReward(2, [Resource.YELLOW])

        assert select_reward.can_select(2)
        assert not select_reward.can_select(1)
        assert not select_reward.can_select(3)

    def test_select_reward_succeeds_for_correct_player(self) -> None:
        select_reward = SelectReward(1, [Resource.YELLOW, Resource.RED])

        result = select_reward.select_reward(1, Resource.YELLOW)

        assert result
        assert select_reward.is_selected()
        assert select_reward.get_selected_resource() == Resource.YELLOW

    def test_select_reward_fails_for_wrong_player(self) -> None:
        select_reward = SelectReward(1, [Resource.YELLOW])

        result = select_reward.select_reward(2, Resource.YELLOW)

        assert not result
        assert not select_reward.is_selected()
        assert select_reward.get_selected_resource() is None

    def test_select_reward_fails_for_unavailable_resource(self) -> None:
        select_reward = SelectReward(1, [Resource.YELLOW])

        result = select_reward.select_reward(1, Resource.RED)

        assert not result
        assert not select_reward.is_selected()

    def test_cannot_select_twice(self) -> None:
        select_reward = SelectReward(1, [Resource.YELLOW, Resource.RED])

        select_reward.select_reward(1, Resource.YELLOW)
        result = select_reward.select_reward(1, Resource.RED)

        assert not result
        assert select_reward.get_selected_resource() == Resource.YELLOW

    def test_can_select_returns_false_after_selection(self) -> None:
        select_reward = SelectReward(1, [Resource.YELLOW])

        assert select_reward.can_select(1)

        select_reward.select_reward(1, Resource.YELLOW)

        assert not select_reward.can_select(1)

    def test_multiple_resources_available(self) -> None:
        resources = [Resource.YELLOW, Resource.RED, Resource.GREEN]
        select_reward = SelectReward(3, resources)

        # Can select any of the available resources
        assert select_reward.select_reward(3, Resource.YELLOW)
        assert select_reward.get_selected_resource() == Resource.YELLOW

    def test_state_before_selection(self) -> None:
        select_reward = SelectReward(1, [Resource.YELLOW, Resource.RED])

        state_str = select_reward.state()
        state: Any = json.loads(state_str)

        assert state["player_id"] == 1
        assert len(state["available_resources"]) == 2
        assert "YELLOW" in state["available_resources"]
        assert "RED" in state["available_resources"]
        assert not state["selected"]
        assert state["selected_resource"] is None

    def test_state_after_selection(self) -> None:
        select_reward = SelectReward(2, [Resource.GREEN, Resource.GOODS])
        select_reward.select_reward(2, Resource.GOODS)

        state_str = select_reward.state()
        state: Any = json.loads(state_str)

        assert state["player_id"] == 2
        assert state["selected"]
        assert state["selected_resource"] == "GOODS"

    def test_requires_at_least_one_resource(self) -> None:
        with pytest.raises(AssertionError):
            SelectReward(1, [])

    def test_available_resources_not_mutated(self) -> None:
        original = [Resource.YELLOW, Resource.RED]
        select_reward = SelectReward(1, original)

        # Mutate original list
        original.clear()

        # SelectReward should still work with its copy
        assert select_reward.select_reward(1, Resource.YELLOW)
