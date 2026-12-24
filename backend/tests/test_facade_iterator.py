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
            revive=lambda engine: setattr(self, "revived", True),
            state=SimpleNamespace(name="AttackingState"),
        )
        self.scene_root = GameObjectGroup("root", "Scene")
        self.reset_called = False

    def record_event(self, pattern, message):
        self.events.append((pattern, message))

    def get_snapshot(self):
        return {"running": self.running}

    def step(self, dt):
        return {"dt": dt}

    def spawn_enemy(self, enemy_type):
        self.spawned_type = enemy_type

    def reset(self):
        self.reset_called = True
        self.running = False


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

    def test_control_pause_and_step(self):
        engine = FakeEngine()
        facade = GameFacade(engine)

        paused = facade.control("pause")
        stepped = facade.control("step")

        self.assertFalse(paused["running"])
        self.assertEqual(stepped, {"dt": 1.0 / 60.0})

    def test_control_reset_and_revive(self):
        engine = FakeEngine()
        facade = GameFacade(engine)

        facade.control("reset")
        facade.control("revive")

        self.assertTrue(engine.reset_called)
        self.assertTrue(engine.revived)

    def test_spawn_input_and_attack(self):
        engine = FakeEngine()
        facade = GameFacade(engine)

        spawned = facade.spawn_enemy("boss")
        input_result = facade.set_input(0.5, -1.0)
        attack_result = facade.attack()

        self.assertEqual(engine.spawned_type, "boss")
        self.assertEqual(spawned, {"running": False})
        self.assertEqual(engine.input_vector, (0.5, -1.0))
        self.assertEqual(input_result, {"ok": True})
        self.assertEqual(attack_result, {"ok": True, "state": "AttackingState"})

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
