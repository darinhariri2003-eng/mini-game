import math
from typing import Any, Dict
from .command import GameCommand, JumpCommand, MoveCommand


class WebSocketInputAdapter:
    """يحوّل رسالة WebSocket الخام إلى كائن GameCommand مناسب."""

    @staticmethod
    def _finite_number(value: Any, field: str) -> float:
        try:
            number = float(value)
        except (TypeError, ValueError) as error:
            raise ValueError(f"{field} must be a finite number") from error
        if not math.isfinite(number):
            raise ValueError(f"{field} must be a finite number")
        return number

    @staticmethod
    def to_command(payload: Dict[str, Any]) -> GameCommand:
        action = str(payload.get("action") or payload.get("type") or "").lower()

        if action == "input":
            return MoveCommand(
                dx=WebSocketInputAdapter._finite_number(payload.get("mx", 0.0), "mx"),
                dy=WebSocketInputAdapter._finite_number(payload.get("my", 0.0), "my"),
            )

        if action in {"move", "walk", "run"}:
            return MoveCommand(
                dx=WebSocketInputAdapter._finite_number(payload.get("dx", 0.0), "dx"),
                dy=WebSocketInputAdapter._finite_number(payload.get("dy", 0.0), "dy"),
                dz=WebSocketInputAdapter._finite_number(payload.get("dz", 0.0), "dz"),
            )

        if action == "jump":
            return JumpCommand(force=float(payload.get("force", 5.0)))

        # افتراضي آمن في حال وصول حركة بدون اسم action صريح
        return MoveCommand(
            dx=WebSocketInputAdapter._finite_number(payload.get("dx", 0.0), "dx"),
            dy=WebSocketInputAdapter._finite_number(payload.get("dy", 0.0), "dy"),
            dz=WebSocketInputAdapter._finite_number(payload.get("dz", 0.0), "dz"),
        )


class StateSnapshotAdapter:
    """ينسّق حالة المحرك إلى شكل JSON واضح للواجهة."""

    @staticmethod
    def adapt_state(raw_state: Any) -> Dict[str, Any]:
        if isinstance(raw_state, dict):
            return {"ok": True, "state": raw_state}
        return {"ok": True, "state": {"value": raw_state}}