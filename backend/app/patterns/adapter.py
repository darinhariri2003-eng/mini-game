from typing import Any, Dict
from .command import GameCommand, JumpCommand, MoveCommand


class WebSocketInputAdapter:
    """يحوّل رسالة WebSocket الخام إلى كائن GameCommand مناسب."""

    @staticmethod
    def to_command(payload: Dict[str, Any]) -> GameCommand:
        action = str(payload.get("action") or payload.get("type") or "").lower()

        if action == "input":
            return MoveCommand(
                dx=float(payload.get("mx", 0.0)),
                dy=float(payload.get("my", 0.0)),
            )

        if action in {"move", "walk", "run"}:
            return MoveCommand(
                dx=float(payload.get("dx", 0.0)),
                dy=float(payload.get("dy", 0.0)),
                dz=float(payload.get("dz", 0.0)),
            )

        if action == "jump":
            return JumpCommand(force=float(payload.get("force", 5.0)))

        # افتراضي آمن في حال وصول حركة بدون اسم action صريح
        return MoveCommand(
            dx=float(payload.get("dx", 0.0)),
            dy=float(payload.get("dy", 0.0)),
            dz=float(payload.get("dz", 0.0)),
        )


class StateSnapshotAdapter:
    """ينسّق حالة المحرك إلى شكل JSON واضح للواجهة."""

    @staticmethod
    def adapt_state(raw_state: Any) -> Dict[str, Any]:
        if isinstance(raw_state, dict):
            return {"ok": True, "state": raw_state}
        return {"ok": True, "state": {"value": raw_state}}