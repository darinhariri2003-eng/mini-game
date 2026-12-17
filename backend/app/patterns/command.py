from abc import ABC, abstractmethod
from typing import Any, List


class GameCommand(ABC):
    """واجهة أساسية لأي أمر يُنفّذ على محرك اللعبة."""

    @abstractmethod
    def execute(self, engine: Any) -> Any:
        raise NotImplementedError


class MoveCommand(GameCommand):
    """أمر تحريك لاعب أو جسم وفق متجه (dx, dy, dz)."""

    def __init__(self, dx: float = 0.0, dy: float = 0.0, dz: float = 0.0) -> None:
        self.dx = dx
        self.dy = dy
        self.dz = dz

    def execute(self, engine: Any) -> Any:
        if hasattr(engine, "move"):
            return engine.move(self.dx, self.dy, self.dz)
        if hasattr(engine, "apply_input"):
            return engine.apply_input({"action": "move", "dx": self.dx, "dy": self.dy, "dz": self.dz})
        if hasattr(engine, "player") and hasattr(engine.player, "set_input"):
            return engine.player.set_input(self.dx, self.dy)
        return {"action": "move", "dx": self.dx, "dy": self.dy, "dz": self.dz}


class JumpCommand(GameCommand):
    """أمر القفز بقوة محددة."""

    def __init__(self, force: float = 5.0) -> None:
        self.force = force

    def execute(self, engine: Any) -> Any:
        if hasattr(engine, "jump"):
            return engine.jump(self.force)
        if hasattr(engine, "apply_input"):
            return engine.apply_input({"action": "jump", "force": self.force})
        return {"action": "jump", "force": self.force}


class CommandInvoker:
    """يستقبل الأوامر وينفّذها ويحتفظ بسجل مختصر لها."""

    def __init__(self) -> None:
        self._queue: List[GameCommand] = []
        self._history: List[GameCommand] = []

    def enqueue(self, command: GameCommand) -> None:
        self._queue.append(command)

    def run_all(self, engine: Any) -> List[Any]:
        results = []
        while self._queue:
            cmd = self._queue.pop(0)
            results.append(cmd.execute(engine))
            self._history.append(cmd)
        return results
    