import uvicorn
from fastapi import FastAPI, HTTPException
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from pydantic import BaseModel
from typing import Dict
from pathlib import Path
from backend import TermStorage, GameSession

app = FastAPI(title="Term Trainer API")

# Serve static files (CSS, JS)
STATIC_DIR = Path(__file__).parent / "static"
app.mount("/static", StaticFiles(directory=str(STATIC_DIR)), name="static")

storage = TermStorage()
game = GameSession(storage)

# Pydantic models
class TermCreate(BaseModel):
    term: str
    meaning: str

class BulkCreate(BaseModel):
    pairs: Dict[str, str]


# Pages
@app.get("/")
async def index():
    return FileResponse("static/index.html")


# API endpoints
@app.get("/api/terms")
def get_terms():
    return storage.all()


@app.get("/api/empty")
def check_empty():
    return {"empty": storage.is_empty()}


@app.post("/api/terms")
def add_term(data: TermCreate):
    ok = storage.add(data.term, data.meaning)
    if not ok:
        raise HTTPException(400, "Оба поля должны быть заполнены")
    return {"ok": True}


@app.post("/api/terms/bulk")
def add_bulk(data: BulkCreate):
    count = storage.add_bulk(data.pairs)
    return {"count": count}


@app.delete("/api/terms/{term}")
def delete_term(term: str):
    ok = storage.delete(term)
    if not ok:
        raise HTTPException(404, "Термин не найден")
    return {"ok": True}


@app.get("/api/random")
def get_random():
    result = game.next_term()
    if result is None:
        raise HTTPException(404, "Нет карточек")
    return {"term": result[0], "meaning": result[1]}


if __name__ == "__main__":
    uvicorn.run("main:app", host="127.0.0.1", port=8000, reload=True)
