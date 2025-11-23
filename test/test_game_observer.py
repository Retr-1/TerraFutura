from src.game_observer import GameObserver


class TestGameObserver:
    def test_notify_calls_registered_observer(self) -> None:
        observer = GameObserver()
        messages: list[str] = []

        def collect_message(msg: str) -> None:
            messages.append(msg)

        observer.register_observer(1, collect_message)
        observer.notify(1, "test message")

        assert len(messages) == 1
        assert messages[0] == "test message"

    def test_notify_ignores_unregistered_player(self) -> None:
        observer = GameObserver()
        messages: list[str] = []

        def collect_message(msg: str) -> None:
            messages.append(msg)

        observer.register_observer(1, collect_message)
        observer.notify(2, "test message")

        assert len(messages) == 0

    def test_multiple_observers_for_different_players(self) -> None:
        observer = GameObserver()
        player1_messages: list[str] = []
        player2_messages: list[str] = []

        def collect_p1(msg: str) -> None:
            player1_messages.append(msg)

        def collect_p2(msg: str) -> None:
            player2_messages.append(msg)

        observer.register_observer(1, collect_p1)
        observer.register_observer(2, collect_p2)

        observer.notify(1, "message for p1")
        observer.notify(2, "message for p2")

        assert len(player1_messages) == 1
        assert player1_messages[0] == "message for p1"
        assert len(player2_messages) == 1
        assert player2_messages[0] == "message for p2"

    def test_notify_all_sends_to_all_observers(self) -> None:
        observer = GameObserver()
        player1_messages: list[str] = []
        player2_messages: list[str] = []

        observer.register_observer(1, lambda msg: player1_messages.append(msg))
        observer.register_observer(2, lambda msg: player2_messages.append(msg))

        observer.notify_all("broadcast message")

        assert len(player1_messages) == 1
        assert player1_messages[0] == "broadcast message"
        assert len(player2_messages) == 1
        assert player2_messages[0] == "broadcast message"

    def test_can_replace_observer_for_same_player(self) -> None:
        observer = GameObserver()
        messages1: list[str] = []
        messages2: list[str] = []

        observer.register_observer(1, lambda msg: messages1.append(msg))
        observer.notify(1, "first")

        observer.register_observer(1, lambda msg: messages2.append(msg))
        observer.notify(1, "second")

        assert len(messages1) == 1
        assert messages1[0] == "first"
        assert len(messages2) == 1
        assert messages2[0] == "second"

    def test_multiple_messages_to_same_observer(self) -> None:
        observer = GameObserver()
        messages: list[str] = []

        observer.register_observer(1, lambda msg: messages.append(msg))
        observer.notify(1, "message 1")
        observer.notify(1, "message 2")
        observer.notify(1, "message 3")

        assert len(messages) == 3
        assert messages == ["message 1", "message 2", "message 3"]
