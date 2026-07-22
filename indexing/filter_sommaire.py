"""
Filtre les textes extraits de data/processed/*.jsonl pour ne garder que
les vrais textes juridiques (decrets/lois/arretes complets), en excluant
les entrees de sommaire (courtes, se terminent par des points de
suspension menant a un numero de page, pas de contenu juridique reel).
"""

import json
import logging
import sys
from pathlib import Path

logger = logging.getLogger("joradp_filter")
logger.setLevel(logging.INFO)
if not logger.handlers:
    _handler = logging.StreamHandler(sys.stdout)
    _handler.setFormatter(logging.Formatter("%(asctime)s %(levelname)s %(message)s"))
    logger.addHandler(_handler)

PROCESSED_DIR = Path("data/processed")
FILTERED_DIR = Path("data/processed_filtered")

# Une entree sommaire est courte et finit typiquement par une ligne de
# points de suspension suivie d'un numero de page. Un vrai texte de loi
# fait largement plus de MIN_LENGTH caracteres.
MIN_LENGTH = 400


def is_sommaire_entry(texte: str) -> bool:
    """Heuristique : une entree sommaire est courte et/ou contient une ligne de points."""
    if len(texte) < MIN_LENGTH:
        return True
    # Ligne de points de suspension typique du sommaire (ex: "..... 4")
    if "........." in texte:
        return True
    return False


def filter_all(source_dir: Path = PROCESSED_DIR, out_dir: Path = FILTERED_DIR) -> tuple[int, int]:
    out_dir.mkdir(parents=True, exist_ok=True)
    kept_total = 0
    dropped_total = 0

    for jsonl_path in sorted(source_dir.glob("*.jsonl")):
        kept = []
        with jsonl_path.open("r", encoding="utf-8") as f:
            for line in f:
                record = json.loads(line)
                if is_sommaire_entry(record["texte"]):
                    dropped_total += 1
                else:
                    kept.append(record)
                    kept_total += 1

        if kept:
            out_path = out_dir / jsonl_path.name
            with out_path.open("w", encoding="utf-8") as f:
                for record in kept:
                    f.write(json.dumps(record, ensure_ascii=False) + "\n")

    return kept_total, dropped_total


if __name__ == "__main__":
    kept, dropped = filter_all()
    logger.info(f"Gardés : {kept} textes juridiques réels")
    logger.info(f"Écartés : {dropped} entrées de sommaire")