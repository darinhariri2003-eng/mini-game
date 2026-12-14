from typing import Any, Dict


class GameEngineFacade:
    """Oyun motoru adımlarını ve durum çıktısını tek bir sade arayüzde toplayan Facade sınıfı."""

    def __init__(self, engine: Any) -> None:
        self.engine = engine

    def step_and_snapshot(self, dt: float = 1.0 / 60.0) -> Dict[str, Any]:
        """Simülasyon adımını çalıştırır ve güncel durum görüntüsünü döndürür."""
        if hasattr(self.engine, "step"):
            self.engine.step(dt)
        elif hasattr(self.engine, "update"):
            self.engine.update(dt)

        if hasattr(self.engine, "get_snapshot"):
            snapshot = self.engine.get_snapshot()
        elif hasattr(self.engine, "to_dict"):
            snapshot = self.engine.to_dict()
        else:
            snapshot = {"durum": "tamam", "dt": dt}

        return {"basarili": True, "snapshot": snapshot}