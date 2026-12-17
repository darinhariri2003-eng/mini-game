from abc import ABC, abstractmethod
from typing import Any, Dict


class SimulationStepTemplate(ABC):
    """Her simülasyon adımının çalışma sırasını sabitleyen Template Method sınıfı."""

    def run_tick(self, engine: Any, dt: float = 1.0 / 60.0) -> Dict[str, Any]:
        """Sabit adım akışını sırayla çalıştırır."""
        self.validate_state(engine, dt)
        self.update_physics(engine, dt)
        self.apply_rules(engine, dt)
        return self.build_snapshot(engine, dt)

    def validate_state(self, engine: Any, dt: float) -> None:
        """Zaman adımı ve simülasyon girdilerini doğrular."""
        if dt <= 0:
            raise ValueError("Zaman adımı (dt) sıfırdan büyük olmalıdır.")

    @abstractmethod
    def update_physics(self, engine: Any, dt: float) -> None:
        """Fizik güncelleme adımını alt sınıflara bırakır."""
        raise NotImplementedError

    def apply_rules(self, engine: Any, dt: float) -> None:
        """Oyun kurallarını ve çarpışma kontrollerini uygular."""
        return None

    def build_snapshot(self, engine: Any, dt: float) -> Dict[str, Any]:
        """Mevcut simülasyon durumunu paketler."""
        if hasattr(engine, "get_snapshot"):
            return engine.get_snapshot()
        return {"dt": dt, "durum": "guncel"}


class StandardGameTick(SimulationStepTemplate):
    """Standart oyun döngüsü için varsayılan simülasyon adımı."""

    def update_physics(self, engine: Any, dt: float) -> None:
        """Motorun fizik adımını ilerletir."""
        if hasattr(engine, "step"):
            engine.step(dt)
        elif hasattr(engine, "update"):
            engine.update(dt)