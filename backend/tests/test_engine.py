import math
import unittest

from app.engine import GameEngine


class TestGameEngine(unittest.TestCase):
    def test_spawn_enemy_rejects_unknown_type_without_changing_scene(self):
        engine = GameEngine()
        enemy_count = len(engine.enemies)

        with self.assertRaisesRegex(ValueError, "Bilinmeyen düşman türü"):
            engine.spawn_enemy("dragon")

        self.assertEqual(len(engine.enemies), enemy_count)

    def test_player_position_is_integrated_once_per_frame(self):
        engine = GameEngine()
        player = engine.player
        player.x = engine.width / 2
        player.y = engine.height / 2
        player.vx = 100.0
        player.vy = 0.0
        for index, enemy in enumerate(engine.enemies):
            enemy.x = 40.0 + index * 10
            enemy.y = 40.0

        dt = 0.1
        damping = math.exp(-11.0 * dt)
        expected_x = player.x + player.vx * damping * dt

        engine.step(dt)

        self.assertAlmostEqual(player.x, expected_x)


if __name__ == "__main__":
    unittest.main()
