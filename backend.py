import json
import os
from random import randint


class TermStorage:
    """Хранилище терминов. Отвечает только за данные и их сохранение."""

    def __init__(self, file_path: str = "data.json"):
        self.file_path = file_path
        self._terms: dict[str, str] = {}
        self.load()

    def load(self) -> None:
        if os.path.exists(self.file_path):
            with open(self.file_path, "r", encoding="utf-8") as f:
                self._terms = json.load(f).get("terms", {})
        else:
            self._terms = {}

    def save(self) -> None:
        with open(self.file_path, "w", encoding="utf-8") as f:
            json.dump({"terms": self._terms}, f, ensure_ascii=False, indent=4)

    # --- Публичный API ---
    def all(self) -> dict[str, str]:
        return dict(self._terms)

    def is_empty(self) -> bool:
        return not self._terms

    def add(self, term: str, meaning: str) -> bool:
        """Возвращает True, если термин сохранён, False — если данные некорректны."""
        term = term.strip()
        meaning = meaning.strip()
        if not term or not meaning:
            return False
        self._terms[term] = meaning
        self.save()
        return True

    def delete(self, term: str) -> bool:
        """Удаляет термин по названию. Возвращает True, если термин найден и удалён."""
        if term in self._terms:
            del self._terms[term]
            self.save()
            return True
        return False

    def random_term(self) -> tuple[str, str] | None:
        if not self._terms:
            return None
        items = list(self._terms.items())
        return items[randint(0, len(items) - 1)]


class GameSession:
    """Логика одной игровой сессии — выдача терминов и проверка ответов."""

    def __init__(self, storage: TermStorage):
        self.storage = storage
        self.current: tuple[str, str] | None = None

    def next_term(self) -> tuple[str, str] | None:
        self.current = self.storage.random_term()
        return self.current

    def reveal(self) -> str | None:
        """Возвращает правильный ответ для текущего термина."""
        return self.current[1] if self.current else None