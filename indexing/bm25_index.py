"""
Index BM25 (recherche par mots-clés) pour completer la recherche
semantique Qdrant. Utile pour les references exactes (numeros de loi,
d'article, dates) que la recherche semantique peut manquer.
"""

import json
import logging
import pickle
import re
import sys
from pathlib import Path

from rank_bm25 import BM25Okapi

from embeddings import load_all_filtered_records

logger = logging.getLogger("joradp_bm25")
logger.setLevel(logging.INFO)
if not logger.handlers:
    _handler = logging.StreamHandler(sys.stdout)
    _handler.setFormatter(logging.Formatter("%(asctime)s %(levelname)s %(message)s"))
    logger.addHandler(_handler)

BM25_INDEX_PATH = Path("data/bm25_index.pkl")


def tokenize(text: str) -> list[str]:
    """Tokenisation simple : minuscule + extraction des mots (lettres/chiffres)."""
    return re.findall(r"\w+", text.lower())


def build_index():
    records = load_all_filtered_records()
    logger.info(f"{len(records)} textes à indexer pour BM25")

    tokenized_corpus = [tokenize(r["texte"]) for r in records]
    bm25 = BM25Okapi(tokenized_corpus)

    with BM25_INDEX_PATH.open("wb") as f:
        pickle.dump({"bm25": bm25, "records": records}, f)

    logger.info(f"Index BM25 sauvegardé dans {BM25_INDEX_PATH}")
    return bm25, records


def load_index():
    if not BM25_INDEX_PATH.exists():
        raise FileNotFoundError(
            f"Index BM25 introuvable ({BM25_INDEX_PATH}). Lance d'abord build_index()."
        )
    with BM25_INDEX_PATH.open("rb") as f:
        data = pickle.load(f)
    return data["bm25"], data["records"]


def search(query: str, top_k: int = 5) -> list[dict]:
    bm25, records = load_index()
    tokenized_query = tokenize(query)
    scores = bm25.get_scores(tokenized_query)

    ranked = sorted(zip(scores, records), key=lambda x: x[0], reverse=True)[:top_k]

    return [
        {
            "score": float(score),
            "titre": record["titre"],
            "texte": record["texte"][:300],
            "numero_jo": record["numero_jo"],
            "annee": record["annee"],
        }
        for score, record in ranked
    ]


if __name__ == "__main__":
    build_index()

    print("\n--- Test de recherche BM25 ---")
    test_query = "création d'une entreprise SARL"
    results = search(test_query)
    print(f"Question test : {test_query}\n")
    for r in results:
        print(f"[score {r['score']:.3f}] JO n°{r['numero_jo']}/{r['annee']} — {r['titre'][:100]}")
        print(f"  {r['texte'][:150]}...")
        print()