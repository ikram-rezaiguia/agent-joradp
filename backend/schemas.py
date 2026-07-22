"""Schemas Pydantic pour les requetes/reponses de l'API."""

from pydantic import BaseModel


class ChatRequest(BaseModel):
    question: str


class TraceStep(BaseModel):
    etape: str
    detail: str
    resultats: list[dict] | None = None


class Source(BaseModel):
    titre: str
    texte: str
    numero_jo: int
    annee: int


class ChatResponse(BaseModel):
    question: str
    answer: str
    sources: list[dict]
    trace: list[dict]