import unittest

from app.patterns import CommandInvoker, MoveCommand, WebSocketInputAdapter


class TestWebSocketInputAdapter(unittest.TestCase):
    def test_input_message_is_converted_and_executed_as_move_command(self):
        class Player:
            def set_input(self, x, y):
                self.input_vector = (x, y)

        class Engine:
            def __init__(self):
                self.player = Player()

        engine = Engine()
        command = WebSocketInputAdapter.to_command(
            {"type": "input", "mx": 0.75, "my": -1}
        )
        invoker = CommandInvoker()

        self.assertIsInstance(command, MoveCommand)
        invoker.enqueue(command)
        invoker.run_all(engine)

        self.assertEqual(engine.player.input_vector, (0.75, -1.0))

    def test_input_message_rejects_non_finite_values(self):
        for value in (float("nan"), float("inf"), -float("inf")):
            with self.subTest(value=value):
                with self.assertRaisesRegex(ValueError, "finite number"):
                    WebSocketInputAdapter.to_command(
                        {"type": "input", "mx": value, "my": 0.0}
                    )

    def test_input_message_rejects_non_numeric_values(self):
        with self.assertRaisesRegex(ValueError, "finite number"):
            WebSocketInputAdapter.to_command(
                {"type": "input", "mx": "north", "my": 0.0}
            )


if __name__ == "__main__":
    unittest.main()
