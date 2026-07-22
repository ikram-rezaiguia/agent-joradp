"""
Génère les embeddings (vecteurs numériques) pour les textes juridiques
filtrés, en vue de leur indexation dans Qdrant.

Modèle choisi : intfloat/multilingual-e5-base
- Multilingue (gère arabe/français/anglais), pertinent vu l'objectif du projet
- Taille raisonnable (278M paramètres) : tourne sur CPU sans souci
- Bon compromis qualité/vitesse pour un corpus de quelques milliers de textes

Important sur le modele e5 : il faut prefixer les textes avec "passage: "
pour l'indexation et "query: " pour les questions au moment de la
recherche (convention imposee par ce modele pour de meilleures
performances, documentee par les auteurs).
"""

import json
import logging
import sys
from pathlib import Path

from sentence_transformers import SentenceTransformer

logger = logging.getLogger("joradp_embeddings")
logger.setLevel(logging.INFO)
if not logger.handlers:
    _handler = logging.StreamHandler(sys.stdout)
    _handler.setFormatter(logging.Formatter("%(asctime)s %(levelname)s %(message)s"))
    logger.addHandler(_handler)

FILTERED_DIR = Path("data/processed_filtered")
MODEL_NAME = "intfloat/multilingual-e5-base"

_model = None


def get_model() -> SentenceTransformer:
    global _model
    if _model is None:
        logger.info(f"Chargement du modèle {MODEL_NAME} (peut prendre 1-2 min la première fois)...")
        _model = SentenceTransformer(MODEL_NAME)
    return _model


def embed_passages(texts: list[str]) -> list[list[float]]:
    """Embed une liste de textes en tant que 'passages' (documents à indexer)."""
    model = get_model()
    prefixed = [f"passage: {t}" for t in texts]
    embeddings = model.encode(prefixed, show_progress_bar=True, batch_size=16)
    return embeddings.tolist()


def embed_query(query: str) -> list[float]:
    """Embed une question utilisateur (préfixe différent, requis par e5)."""
    model = get_model()
    embedding = model.encode([f"query: {query}"])
    return embedding[0].tolist()


def load_all_filtered_records(source_dir: Path = FILTERED_DIR) -> list[dict]:
    records = []
    for jsonl_path in sorted(source_dir.glob("*.jsonl")):
        with jsonl_path.open("r", encoding="utf-8") as f:
            for line in f:
                records.append(json.loads(line))
    return records


if __name__ == "__main__":
    records = load_all_filtered_records()
    logger.info(f"{len(records)} textes chargés depuis {FILTERED_DIR}")

    if records:
        sample_texts = [r["texte"] for r in records[:3]]
        sample_embeddings = embed_passages(sample_texts)
        logger.info(f"Test réussi : {len(sample_embeddings)} embeddings générés")
        logger.info(f"Dimension d'un embedding : {len(sample_embeddings[0])}")
    else:
        logger.error(f"Aucun texte trouvé dans {FILTERED_DIR}. As-tu lancé filter_sommaire.py ?")