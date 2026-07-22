"""
Retriever hybride : combine la recherche semantique (Qdrant) et la
recherche par mots-cles (BM25) en un seul classement.

Methode utilisee : Reciprocal Rank Fusion (RRF). Plutot que de comparer
des scores de nature differente (similarite cosinus vs score BM25, pas
directement comparables), RRF combine les RANGS de chaque methode.
Un document bien classe par les deux methodes remonte en tete.
"""

import logging
import sys
from collections import defaultdict

import vector_store
import bm25_index

logger = logging.getLogger("joradp_hybrid")
logger.setLevel(logging.INFO)
if not logger.handlers:
    _handler = logging.StreamHandler(sys.stdout)
    _handler.setFormatter(logging.Formatter("%(asctime)s %(levelname)s %(message)s"))
    logger.addHandler(_handler)

RRF_K = 60  # constante standard de la methode RRF (attenue le poids des rangs bas)


def reciprocal_rank_fusion(
    semantic_results: list[dict], keyword_results: list[dict], top_k: int = 5
) -> list[dict]:
    scores = defaultdict(float)
    doc_by_key = {}

    for rank, doc in enumerate(semantic_results):
        key = (doc["numero_jo"], doc["annee"], doc["titre"])
        scores[key] += 1 / (RRF_K + rank + 1)
        doc_by_key[key] = doc

    for rank, doc in enumerate(keyword_results):
        key = (doc["numero_jo"], doc["annee"], doc["titre"])
        scores[key] += 1 / (RRF_K + rank + 1)
        doc_by_key[key] = doc

    ranked_keys = sorted(scores.keys(), key=lambda k: scores[k], reverse=True)[:top_k]

    return [
        {**doc_by_key[key], "rrf_score": scores[key]}
        for key in ranked_keys
    ]


def hybrid_search(query: str, top_k: int = 5, candidates_per_method: int = 15) -> list[dict]:
    """
    Recherche hybride : recupere top-N candidats de chaque methode,
    puis fusionne par RRF pour ne garder que les top_k finaux.
    """
    semantic_results = vector_store.search(query, top_k=candidates_per_method)
    keyword_results = bm25_index.search(query, top_k=candidates_per_method)

    return reciprocal_rank_fusion(semantic_results, keyword_results, top_k=top_k)


if __name__ == "__main__":
    test_query = "création d'une entreprise SARL"
    results = hybrid_search(test_query)

    print(f"Question test : {test_query}\n")
    for r in results:
        print(f"[RRF {r['rrf_score']:.4f}] JO n°{r['numero_jo']}/{r['annee']} — {r['titre'][:100]}")
        print(f"  {r['texte'][:150]}...")
        print()