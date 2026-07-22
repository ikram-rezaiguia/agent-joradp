"""Point d'entree principal du backend FastAPI."""

import sys
import logging
from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

# Permet d'importer chat.py et schemas.py situes dans backend/routes et backend/
sys.path.append(str(Path(__file__).resolve().parent))
sys.path.append(str(Path(__file__).resolve().parent / "routes"))

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")

from routes.chat import router as chat_router  # noqa: E402

app = FastAPI(title="Agent JORADP", description="Agent RAG juridique sur le Journal Officiel algérien")

# Autorise le frontend (React, sur un autre port) a appeler cette API.
# A restreindre a l'URL exacte du frontend avant une mise en production reelle.
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse

app.include_router(chat_router, prefix="/api")

# Détermination absolue des dossiers du frontend
BASE_DIR = Path(__file__).resolve().parent.parent
FRONTEND_DIR = BASE_DIR / "frontend"
INDEX_FILE = FRONTEND_DIR / "index.html"

if FRONTEND_DIR.exists():
    app.mount("/static", StaticFiles(directory=str(FRONTEND_DIR)), name="static")

@app.get("/")
def read_root():
    if INDEX_FILE.exists():
        return FileResponse(INDEX_FILE)
    return {"status": "ok", "message": "Agent JORADP API is running. Frontend file not found."}


@app.get("/health")
def health():
    return {"status": "ok"}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)