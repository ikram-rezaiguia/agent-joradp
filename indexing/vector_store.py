"""
Indexe les textes juridiques filtrés (embeddings + métadonnées) dans
Qdrant, en mode local (pas de serveur externe requis).
"""

import logging
import sys
import uuid
from pathlib import Path

from qdrant_client import QdrantClient
from qdrant_client.models import Distance, VectorParams, PointStruct

from embeddings import embed_passages, embed_query, load_all_filtered_records

logger = logging.getLogger("joradp_vector_store")
logger.setLevel(logging.INFO)
if not logger.handlers:
    _handler = logging.StreamHandler(sys.stdout)
    _handler.setFormatter(logging.Formatter("%(asctime)s %(levelname)s %(message)s"))
    logger.addHandler(_handler)

QDRANT_PATH = "./qdrant_local_data"
COLLECTION_NAME = "joradp_textes"
EMBEDDING_DIM = 768
BATCH_SIZE = 16


def get_client() -> QdrantClient:
    return QdrantClient(path=QDRANT_PATH)


def ensure_collection(client: QdrantClient):
    existing = [c.name for c in client.get_collections().collections]
    if COLLECTION_NAME not in existing:
        client.create_collection(
            collection_name=COLLECTION_NAME,
            vectors_config=VectorParams(size=EMBEDDING_DIM, distance=Distance.COSINE),
        )
        logger.info(f"Collection '{COLLECTION_NAME}' créée")
    else:
        logger.info(f"Collection '{COLLECTION_NAME}' déjà existante")


def index_all():
    client = get_client()
    ensure_collection(client)

    records = load_all_filtered_records()
    logger.info(f"{len(records)} textes à indexer")

    for i in range(0, len(records), BATCH_SIZE):
        batch = records[i:i + BATCH_SIZE]
        texts = [r["texte"] for r in batch]
        vectors = embed_passages(texts)

        points = [
            PointStruct(
                id=str(uuid.uuid4()),
                vector=vector,
                payload={
                    "titre": record["titre"],
                    "texte": record["texte"],
                    "numero_jo": record["numero_jo"],
                    "annee": record["annee"],
                    "langue": record["langue"],
                    "source_file": record["source_file"],
                },
            )
            for record, vector in zip(batch, vectors)
        ]

        client.upsert(collection_name=COLLECTION_NAME, points=points)
        logger.info(f"Indexé {min(i + BATCH_SIZE, len(records))}/{len(records)}")

    logger.info("Indexation terminée")


def search(query: str, top_k: int = 5) -> list[dict]:
    client = get_client()
    query_vector = embed_query(query)

    results = client.query_points(
        collection_name=COLLECTION_NAME,
        query=query_vector,
        limit=top_k,
    ).points

    return [
        {
            "score": r.score,
            "titre": r.payload["titre"],
            "texte": r.payload["texte"][:300],
            "numero_jo": r.payload["numero_jo"],
            "annee": r.payload["annee"],
        }
        for r in results
    ]


if __name__ == "__main__":
    index_all()

    print("\n--- Test de recherche ---")
    test_query = "création d'une entreprise SARL"
    results = search(test_query)
    print(f"Question test : {test_query}\n")
    for r in results:
        print(f"[score {r['score']:.3f}] JO n°{r['numero_jo']}/{r['annee']} — {r['titre'][:100]}")
        print(f"  {r['texte'][:150]}...")
        print()