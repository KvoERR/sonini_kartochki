import json
import os
from random import randint
from pathlib import Path

DATA_DIR = Path(__file__).parent / "data"
TERMS_FILE = DATA_DIR / "terms.json"


class TermStorage:
    def __init__(self, path: str | None = None):
        if path:
            TERMS_FILE.parent.mkdir(parents=True, exist_ok=True)
            self._file = Path(path)
        else:
            TERMS_FILE.parent.mkdir(parents=True, exist_ok=True)
            self._file = TERMS_FILE
        self._terms: dict[str, str] = {}
        self._loaded = False

    def _ensure_dir(self):
        self._file.parent.mkdir(parents=True, exist_ok=True)

    def _ensure_loaded(self):
        if self._loaded:
            return
        self._ensure_dir()
        if self._file.exists():
            with open(self._file, "r", encoding="utf-8") as f:
                self._terms = json.load(f)
        else:
            self._terms = {}
        self._loaded = True

    def _save(self):
        self._ensure_dir()
        with open(self._file, "w", encoding="utf-8") as f:
            json.dump(self._terms, f, ensure_ascii=False, indent=2)

    def all(self) -> dict[str, str]:
        self._ensure_loaded()
        return dict(self._terms)

    def is_empty(self) -> bool:
        self._ensure_loaded()
        return not self._terms

    def add(self, term: str, meaning: str) -> bool:
        self._ensure_loaded()
        term, meaning = term.strip(), meaning.strip()
        if not term or not meaning:
            return False
        self._terms[term] = meaning
        self._save()
        return True

    def delete(self, term: str) -> bool:
        self._ensure_loaded()
        if term in self._terms:
            del self._terms[term]
            self._save()
            return True
        return False

    def add_bulk(self, pairs: dict[str, str]) -> int:
        self._ensure_loaded()
        count = 0
        for term, meaning in pairs.items():
            term, meaning = term.strip(), meaning.strip()
            if term and meaning:
                self._terms[term] = meaning
                count += 1
        if count:
            self._save()
        return count

    def random_term(self) -> tuple[str, str] | None:
        self._ensure_loaded()
        if not self._terms:
            return None
        items = list(self._terms.items())
        return items[randint(0, len(items) - 1)]


class GameSession:
    def __init__(self, storage: TermStorage):
        self.storage = storage
        self.current: tuple[str, str] | None = None

    def next_term(self) -> tuple[str, str] | None:
        self.current = self.storage.random_term()
        return self.current
