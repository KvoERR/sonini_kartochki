import json
from random import randint
import flet as ft


class TermStorage:
    def __init__(self, prefs: ft.SharedPreferences):
        self.prefs = prefs
        self._terms: dict[str, str] = {}
        self._loaded = False

    async def _ensure_loaded(self):
        if self._loaded:
            return
        stored = await self.prefs.get("terms")
        self._terms = json.loads(stored) if stored else {}
        self._loaded = True

    async def _save(self):
        await self.prefs.set("terms", json.dumps(self._terms))

    async def all(self) -> dict[str, str]:
        await self._ensure_loaded()
        return dict(self._terms)

    async def is_empty(self) -> bool:
        await self._ensure_loaded()
        return not self._terms

    async def add(self, term: str, meaning: str) -> bool:
        await self._ensure_loaded()
        term, meaning = term.strip(), meaning.strip()
        if not term or not meaning:
            return False
        self._terms[term] = meaning
        await self._save()
        return True

    async def delete(self, term: str) -> bool:
        await self._ensure_loaded()
        if term in self._terms:
            del self._terms[term]
            await self._save()
            return True
        return False

    async def add_bulk(self, pairs: dict[str, str]) -> int:
        await self._ensure_loaded()
        count = 0
        for term, meaning in pairs.items():
            term, meaning = term.strip(), meaning.strip()
            if term and meaning:
                self._terms[term] = meaning
                count += 1
        if count:
            await self._save()
        return count

    async def random_term(self) -> tuple[str, str] | None:
        await self._ensure_loaded()
        if not self._terms:
            return None
        items = list(self._terms.items())
        return items[randint(0, len(items) - 1)]


class GameSession:
    def __init__(self, storage: TermStorage):
        self.storage = storage
        self.current: tuple[str, str] | None = None

    async def next_term(self) -> tuple[str, str] | None:
        self.current = await self.storage.random_term()
        return self.current

    async def reveal(self) -> str | None:
        return self.current[1] if self.current else None