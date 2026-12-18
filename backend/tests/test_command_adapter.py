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


if __name__ == "__main__":
    unittest.main()
