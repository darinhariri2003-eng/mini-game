from typing import Any, Dict, List

from .composite import BaseCharacter, GameObjectGroup
from .iterator import GameObjectIterator


class GameFacade:
    def __init__(self, engine: Any):
        self._engine = engine

    def get_snapshot(self) -> Dict[str, Any]:
        return self._engine.get_snapshot()

    def control(self, action: str) -> Dict[str, Any]:
        if action == "start":
            self._engine.running = True
            self._engine.record_event("Observer", "Game loop started (running=True)")
        elif action == "pause":
            self._engine.running = False
            self._engine.record_event("Observer", "Game loop paused (running=False)")
        elif action == "step":
            return self._engine.step(1.0 / 60.0)
        elif action == "reset":
            self._engine.reset()
        elif action == "revive":
            self._engine.player.revive(self._engine)
        else:
            raise ValueError(f"Bilinmeyen oyun kontrolü: {action}")
        return self.get_snapshot()

    def spawn_enemy(self, enemy_type: str) -> Dict[str, Any]:
        self._engine.spawn_enemy(enemy_type)
        return self.get_snapshot()

    def set_input(self, mx: float, my: float) -> Dict[str, bool]:
        self._engine.player.set_input(mx, my)
        return {"ok": True}

    def attack(self) -> Dict[str, Any]:
        started = self._engine.player.attack(self._engine)
        return {"ok": started, "state": self._engine.player.state.name}

    def get_scene_objects(self) -> List[Dict[str, Any]]:
        objects = []
        for game_object in GameObjectIterator(self._engine.scene_root):
            item = {
                "id": game_object.id,
                "name": game_object.name,
                "type": "group" if isinstance(game_object, GameObjectGroup) else "character",
            }
            if isinstance(game_object, GameObjectGroup):
                item["children_count"] = len(game_object.children)
            elif isinstance(game_object, BaseCharacter):
                item["role"] = game_object.role
                item["alive"] = game_object.entity.alive
            objects.append(item)
        return objects
