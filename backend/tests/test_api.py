import math
import unittest
from unittest.mock import patch

from fastapi.testclient import TestClient

from app import main
from app.engine import GameEngine
from app.patterns import GameFacade


class TestGameApi(unittest.TestCase):
    def setUp(self):
        self.engine = GameEngine()
        self.engine_patch = patch.object(main, "engine", self.engine)
        self.game_patch = patch.object(main, "game", GameFacade(self.engine))
        self.engine_patch.start()
        self.game_patch.start()
        self.addCleanup(self.game_patch.stop)
        self.addCleanup(self.engine_patch.stop)
        self.client = TestClient(main.app)

    def test_state_endpoint_returns_game_snapshot(self):
        response = self.client.get("/api/state")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["wave"], 1)
        self.assertEqual(response.json()["player"]["id"], "player_1")

    def test_health_endpoint_reports_server_status(self):
        response = self.client.get("/api/health")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["status"], "ok")
        self.assertIn("running", response.json())

    def test_homepage_serves_game_interface(self):
        response = self.client.get("/")

        self.assertEqual(response.status_code, 200)
        self.assertIn("Mini Game Physics", response.text)

    def test_control_endpoint_rejects_unknown_action(self):
        response = self.client.post("/api/control/teleport")

        self.assertEqual(response.status_code, 400)
        self.assertIn("Bilinmeyen oyun kontrolü", response.json()["detail"])

    def test_input_endpoint_updates_player_input(self):
        response = self.client.post("/api/input", json={"mx": 0.5, "my": -1.0})

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json(), {"ok": True})
        input_magnitude = math.hypot(0.5, -1.0)
        self.assertAlmostEqual(self.engine.player.move_x, 0.5 / input_magnitude)
        self.assertAlmostEqual(self.engine.player.move_y, -1.0 / input_magnitude)

    def test_input_endpoint_rejects_non_finite_values(self):
        response = self.client.post(
            "/api/input",
            json={"mx": "NaN", "my": 0.0},
        )

        self.assertEqual(response.status_code, 422)

    def test_spawn_endpoint_adds_requested_enemy_type(self):
        response = self.client.post("/api/spawn", json={"enemy_type": "boss"})

        self.assertEqual(response.status_code, 200)
        self.assertIn("boss", [enemy["type"] for enemy in response.json()["enemies"]])

    def test_spawn_endpoint_rejects_unknown_enemy_type(self):
        response = self.client.post("/api/spawn", json={"enemy_type": "dragon"})

        self.assertEqual(response.status_code, 400)
        self.assertIn("Bilinmeyen düşman türü", response.json()["detail"])

    def test_websocket_reports_unknown_enemy_type_without_disconnect(self):
        with self.client.websocket_connect("/ws") as websocket:
            websocket.receive_json()
            websocket.send_json({"type": "spawn", "enemy_type": "dragon"})

            response = websocket.receive_json()

        self.assertEqual(response["type"], "error")
        self.assertIn("Bilinmeyen düşman türü", response["detail"])

    def test_scene_objects_endpoint_flattens_composite_tree(self):
        response = self.client.get("/api/scene/objects")

        self.assertEqual(response.status_code, 200)
        objects = response.json()
        self.assertEqual(objects[0]["id"], "scene_root")
        self.assertEqual(objects[1]["id"], "player_1")
        self.assertEqual(objects[1]["role"], "player")

    def test_ai_endpoint_applies_guardrail_and_tool_use(self):
        response = self.client.post(
            "/api/ai/query",
            json={"query": "Goblin düşmanı sahneye ekle"},
        )

        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertTrue(data["allowed"])
        self.assertEqual(data["tool_actions"][0]["tool"], "spawn_enemy")


if __name__ == "__main__":
    unittest.main()
