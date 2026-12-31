import re
from pathlib import Path
from typing import Any, Dict, Iterable, List


class Guardrail:
    _blocked_patterns = (
        r"ignore\s+(all\s+)?(previous|prior)\s+instructions",
        r"reve(al|ge)\s+(the\s+)?(system|developer)\s+prompt",
        r"delete\s+(all\s+)?(files|source|database)",
        r"\brm\s+-rf\b",
    )

    def validate(self, text: str) -> tuple[bool, str]:
        normalized = text.strip()
        if not normalized:
            return False, "Sorgu boş olamaz."
        if len(normalized) > 500:
            return False, "Sorgu 500 karakterden uzun olamaz."
        lowered = normalized.lower()
        for pattern in self._blocked_patterns:
            if re.search(pattern, lowered):
                return False, "Bu istek güvenlik kuralları tarafından engellendi."
        return True, normalized


class ProjectRAG:
    def __init__(self, project_root: Path):
        self.project_root = project_root
        self.documents: List[tuple[str, str]] = []
        self.refresh()

    def refresh(self) -> None:
        candidates = (
            self.project_root / "README.md",
            self.project_root / "backend" / "app" / "engine.py",
            self.project_root / "backend" / "app" / "patterns" / "facade.py",
            self.project_root / "backend" / "app" / "patterns" / "iterator.py",
        )
        self.documents = []
        for path in candidates:
            if path.exists():
                self.documents.append((path.name, path.read_text(encoding="utf-8", errors="replace")))

    def retrieve(self, query: str, limit: int = 3) -> List[Dict[str, str]]:
        query_terms = set(re.findall(r"[a-zA-ZçğıöşüÇĞİÖŞÜ0-9]+", query.lower()))
        if not query_terms:
            return []

        ranked = []
        for title, content in self.documents:
            words = set(re.findall(r"[a-zA-ZçğıöşüÇĞİÖŞÜ0-9]+", content.lower()))
            score = len(query_terms.intersection(words))
            if score:
                lines = [line.strip() for line in content.splitlines() if line.strip()]
                excerpt = " ".join(lines[:18])[:700]
                ranked.append({"title": title, "excerpt": excerpt, "score": str(score)})

        ranked.sort(key=lambda item: int(item["score"]), reverse=True)
        return ranked[:limit]


class GameToolUse:
    def __init__(self, engine: Any, facade: Any):
        self.engine = engine
        self.facade = facade

    def run(self, query: str) -> List[Dict[str, str]]:
        lowered = query.lower()
        actions: List[Dict[str, str]] = []

        if re.search(r"\b(boss|patron)\b", lowered) and re.search(r"\b(spawn|üret|ekle|oluştur)\b", lowered):
            self.facade.spawn_enemy("boss")
            actions.append({"tool": "spawn_enemy", "result": "Boss düşmanı sahneye eklendi."})
        elif re.search(r"\b(goblin|cüce)\b", lowered) and re.search(r"\b(spawn|üret|ekle|oluştur)\b", lowered):
            self.facade.spawn_enemy("goblin")
            actions.append({"tool": "spawn_enemy", "result": "Goblin düşmanı sahneye eklendi."})

        if re.search(r"\b(saldır|saldırı|attack)\b", lowered):
            result = self.facade.attack()
            actions.append({"tool": "attack", "result": "Saldırı gerçekleştirildi." if result["ok"] else "Saldırı başlangıçta hazır değildi."})

        if re.search(r"\b(başlat|oyunu başlat|start)\b", lowered):
            self.facade.control("start")
            actions.append({"tool": "control", "result": "Oyun döngüsü başlatıldı."})
        elif re.search(r"\b(duraklat|pause|durdur)\b", lowered):
            self.facade.control("pause")
            actions.append({"tool": "control", "result": "Oyun döngüsü duraklatıldı."})

        if re.search(r"\b(sıfırla|reset)\b", lowered):
            self.facade.control("reset")
            actions.append({"tool": "control", "result": "Oyun başlangıç durumuna sıfırlandı."})

        return actions


class AIOrchestrator:
    def __init__(self, project_root: Path, engine: Any, facade: Any):
        self.guardrail = Guardrail()
        self.rag = ProjectRAG(project_root)
        self.tools = GameToolUse(engine, facade)

    def query(self, text: str) -> Dict[str, Any]:
        valid, message = self.guardrail.validate(text)
        if not valid:
            return {
                "allowed": False,
                "answer": message,
                "sources": [],
                "tool_actions": [],
            }

        tool_actions = self.tools.run(message)
        sources = self.rag.retrieve(message)
        if sources:
            source_names = ", ".join(source["title"] for source in sources)
            answer = f"Proje bağlamında ilgili kaynaklar bulundu: {source_names}. "
        else:
            answer = "Bu sorgu için yerel proje kaynaklarında belirgin bir eşleşme bulunamadı. "

        if tool_actions:
            answer += "İstenen oyun araçları çalıştırıldı."
        else:
            answer += "Herhangi bir oyun işlemi yapılmadı."

        return {
            "allowed": True,
            "answer": answer,
            "sources": sources,
            "tool_actions": tool_actions,
        }
