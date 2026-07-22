"""
Parser pour les PDF du JORADP.

Point critique decouvert par inspection manuelle : le JO est imprime en
DEUX COLONNES par page. Une extraction naive (lecture ligne par ligne sur
toute la largeur) melange les deux colonnes phrase par phrase et rend le
texte incoherent. Ce parser extrait donc chaque colonne separement
(gauche du haut en bas, puis droite du haut en bas).
"""

import re
import json
import logging
import sys
from pathlib import Path
from dataclasses import dataclass, asdict

import pdfplumber

logger = logging.getLogger("joradp_parser")
logger.setLevel(logging.INFO)
if not logger.handlers:
    _handler = logging.StreamHandler(sys.stdout)
    _handler.setFormatter(logging.Formatter("%(asctime)s %(levelname)s %(message)s"))
    logger.addHandler(_handler)

RAW_DIR = Path("data/raw")
PROCESSED_DIR = Path("data/processed")

# Marge en haut/bas de page a ignorer (en-tete/pied de page repetitifs :
# date, numero du JO, titre "JOURNAL OFFICIEL...")
TOP_MARGIN_RATIO = 0.06
BOTTOM_MARGIN_RATIO = 0.04


@dataclass
class Article:
    numero_jo: int
    annee: int
    langue: str
    page: int
    titre: str          # ex: "Décret présidentiel n° 26-231 du ..."
    texte: str
    source_file: str


def dedupe_consecutive_lines(text: str) -> str:
    """
    Supprime les lignes consecutives strictement identiques.
    Corrige les duplications observees sur certains titres (cause exacte
    non confirmee : probablement chevauchement de rendu PDF), sans
    dependre de la comprehension du bug source.
    """
    lines = text.split("\n")
    cleaned = []
    for line in lines:
        if not cleaned or line.strip() != cleaned[-1].strip():
            cleaned.append(line)
    return "\n".join(cleaned)


def extract_two_columns(page) -> str:
    """
    Extrait le texte d'une page en respectant la mise en page a deux
    colonnes : toute la colonne gauche d'abord (haut -> bas), puis toute
    la colonne droite.
    """
    width = page.width
    height = page.height

    top = height * TOP_MARGIN_RATIO
    bottom = height * (1 - BOTTOM_MARGIN_RATIO)

    left_bbox = (0, top, width / 2, bottom)
    right_bbox = (width / 2, top, width, bottom)

    left_text = page.within_bbox(left_bbox).extract_text() or ""
    right_text = page.within_bbox(right_bbox).extract_text() or ""

    return left_text.strip() + "\n" + right_text.strip()


def extract_full_text(pdf_path: Path) -> str:
    """Extrait le texte complet d'un PDF, colonne par colonne, page par page."""
    full_text = []
    with pdfplumber.open(pdf_path) as pdf:
        for page in pdf.pages:
            full_text.append(extract_two_columns(page))
    joined = "\n".join(full_text)
    return dedupe_consecutive_lines(joined)


# Marqueurs de debut de texte juridique en francais.
# A etendre au fur et a mesure des formats rencontres.
FR_SPLIT_PATTERN = re.compile(
    r"(?=^(?:Décret présidentiel|Décret exécutif|Arrêté|Décision|Loi n°|"
    r"Ordonnance n°|Avis|Communication)\b.*$)",
    re.MULTILINE,
)


def split_into_articles(text: str, langue: str = "fr") -> list[str]:
    """
    Decoupe le texte brut d'un JO en blocs correspondant chacun a un
    texte juridique (decret, arrete, loi...). Version initiale pour le
    francais ; le decoupage arabe necessitera des marqueurs specifiques
    (a valider separement, le sens de lecture RTL complique le crop
    par colonnes -> a tester avant de reutiliser ce meme decoupage).
    """
    if langue != "fr":
        raise NotImplementedError(
            "Decoupage arabe non implemente : le RTL peut demander une "
            "logique de colonnes inversee, a valider sur un exemple reel."
        )

    chunks = FR_SPLIT_PATTERN.split(text)
    chunks = [c.strip() for c in chunks if c.strip()]
    # Le tout premier bloc est toujours la page de couverture / sommaire
    # (texte avant le premier marqueur juridique reconnu), pas un vrai texte de loi.
    if chunks:
        chunks = chunks[1:]
    return chunks


def parse_pdf(pdf_path: Path) -> list[Article]:
    """Parse un PDF du JO et retourne la liste des articles/textes qu'il contient."""
    # Le nom de fichier suit le pattern F{annee}{numero:03d}.pdf ou A{annee}{numero:03d}.pdf
    match = re.match(r"([AF])(\d{4})(\d{3})\.pdf", pdf_path.name)
    if not match:
        logger.warning(f"Nom de fichier inattendu, ignore : {pdf_path.name}")
        return []

    prefix, annee, numero = match.groups()
    langue = "ar" if prefix == "A" else "fr"

    if langue != "fr":
        logger.info(f"Parsing arabe pas encore implemente, ignore : {pdf_path.name}")
        return []

    full_text = extract_full_text(pdf_path)
    blocks = split_into_articles(full_text, langue=langue)

    articles = []
    for block in blocks:
        first_line = block.split("\n", 1)[0].strip()
        articles.append(
            Article(
                numero_jo=int(numero),
                annee=int(annee),
                langue=langue,
                page=0,  # a affiner : necessiterait de tracker la page pendant le split
                titre=first_line[:200],
                texte=block,
                source_file=pdf_path.name,
            )
        )
    return articles


def parse_all(raw_dir: Path = RAW_DIR, out_dir: Path = PROCESSED_DIR) -> int:
    out_dir.mkdir(parents=True, exist_ok=True)
    total = 0

    for pdf_path in sorted(raw_dir.rglob("*.pdf")):
        try:
            articles = parse_pdf(pdf_path)
        except NotImplementedError as e:
            logger.info(f"{pdf_path.name} : {e}")
            continue
        except Exception as e:
            logger.error(f"Erreur parsing {pdf_path.name} : {e}")
            continue

        if not articles:
            continue

        out_path = out_dir / (pdf_path.stem + ".jsonl")
        with out_path.open("w", encoding="utf-8") as f:
            for art in articles:
                f.write(json.dumps(asdict(art), ensure_ascii=False) + "\n")

        logger.info(f"{pdf_path.name} -> {len(articles)} textes extraits")
        total += len(articles)

    return total


if __name__ == "__main__":
    print("Parsing de tout le corpus français...")
    total = parse_all()
    print(f"Terminé : {total} textes extraits au total, sauvegardés dans data/processed/")