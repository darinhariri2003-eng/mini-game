import unittest
from types import SimpleNamespace

from app.patterns import BaseCharacter, GameFacade, GameObjectGroup, GameObjectIterator


class FakeEngine:
    def __init__(self):
        self.running = False
        self.events = []
        self.player = SimpleNamespace(
            set_input=lambda mx, my: setattr(self, "input_vector", (mx, my)),
            attack=lambda engine: True,
            state=SimpleNamespace(name="AttackingState"),
        )
        self.scene_root = GameObjectGroup("root", "Scene")

    def record_event(self, pattern, message):
        self.events.append((pattern, message))

    def get_snapshot(self):
        return {"running": self.running}

    def step(self, dt):
        return {"dt": dt}

    def spawn_enemy(self, enemy_type):
        self.spawned_type = enemy_type


class TestGameObjectIterator(unittest.TestCase):
    def test_traverses_nested_groups_depth_first(self):
        root = GameObjectGroup("root", "Scene")
        first = BaseCharacter(SimpleNamespace(id="first", name="First"))
        nested = GameObjectGroup("nested", "Nested")
        second = BaseCharacter(SimpleNamespace(id="second", name="Second"))
        nested.add(second)
        root.add(first)
        root.add(nested)

        self.assertEqual(
            [obj.id for obj in GameObjectIterator(root)],
            ["root", "first", "nested", "second"],
        )


class TestGameFacade(unittest.TestCase):
    def test_control_start_updates_engine_and_returns_snapshot(self):
        engine = FakeEngine()

        result = GameFacade(engine).control("start")

        self.assertTrue(engine.running)
        self.assertEqual(engine.events[0][0], "Observer")
        self.assertEqual(result, {"running": True})

    def test_scene_objects_flattens_tree_using_iterator(self):
        engine = FakeEngine()
        engine.scene_root.add(
            BaseCharacter(
                SimpleNamespace(id="player", name="Hero", alive=True),
                role="player",
            )
        )

        objects = GameFacade(engine).get_scene_objects()

        self.assertEqual(objects[0]["id"], "root")
        self.assertEqual(objects[1]["role"], "player")
        self.assertTrue(objects[1]["alive"])


if __name__ == "__main__":
    unittest.main()
