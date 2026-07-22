"""
Scraper pour le Journal Officiel de la République Algérienne (JORADP).

Pattern d'URL confirmé par inspection manuelle du site (juillet 2026) :
    Arabe   : https://www.joradp.dz/FTP/jo-arabe/{annee}/A{annee}{numero:03d}.pdf
    Francais: https://www.joradp.dz/FTP/jo-francais/{annee}/F{annee}{numero:03d}.pdf

Exemples verifies :
    https://www.joradp.dz/FTP/jo-arabe/2026/A2026050.pdf
    https://www.joradp.dz/FTP/jo-francais/2026/F2026050.pdf
"""

import requests
import time
import logging
import ssl
import sys
import certifi
from pathlib import Path
from dataclasses import dataclass
from requests.adapters import HTTPAdapter

# Config logging explicite -> stdout, pour eviter les soucis de root logger
# deja configure par certains environnements (jupyter, conda, IDE...)
logger = logging.getLogger("joradp_scraper")
logger.setLevel(logging.INFO)
if not logger.handlers:
    _handler = logging.StreamHandler(sys.stdout)
    _handler.setFormatter(logging.Formatter("%(asctime)s %(levelname)s %(message)s"))
    logger.addHandler(_handler)


class LegacySSLAdapter(HTTPAdapter):
    """
    Le serveur joradp.dz utilise une vieille configuration TLS qui necessite
    la 'legacy renegotiation', desactivee par defaut depuis OpenSSL 3.x.
    Cet adaptateur reactive cette option uniquement pour ce site.
    """
    def init_poolmanager(self, *args, **kwargs):
        context = ssl.create_default_context(cafile=certifi.where())
        context.options |= 0x4  # SSL_OP_LEGACY_SERVER_CONNECT
        context.set_ciphers("DEFAULT@SECLEVEL=1")
        kwargs["ssl_context"] = context
        return super().init_poolmanager(*args, **kwargs)


def get_session() -> requests.Session:
    session = requests.Session()
    session.mount("https://www.joradp.dz", LegacySSLAdapter())
    return session

PDF_URL_PATTERNS = {
    "ar": "https://www.joradp.dz/FTP/jo-arabe/{annee}/A{annee}{numero:03d}.pdf",
    "fr": "https://www.joradp.dz/FTP/jo-francais/{annee}/F{annee}{numero:03d}.pdf",
}

RAW_DIR = Path("data/raw")
HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                  "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0 Safari/537.36"
}
RATE_LIMIT_SECONDS = 2.0  # pause entre requêtes, politesse envers le serveur


@dataclass
class JOReference:
    annee: int
    numero: int
    langue: str = "ar"  # "ar" ou "fr"

    @property
    def prefix(self) -> str:
        return "A" if self.langue == "ar" else "F"

    @property
    def filename(self) -> str:
        return f"{self.prefix}{self.annee}{self.numero:03d}.pdf"

    @property
    def url(self) -> str:
        return PDF_URL_PATTERNS[self.langue].format(annee=self.annee, numero=self.numero)


def download_pdf(ref: JOReference, dest_dir: Path = RAW_DIR) -> Path | None:
    """Télécharge un PDF du JO s'il n'existe pas déjà localement."""
    lang_dir = dest_dir / ref.langue
    lang_dir.mkdir(parents=True, exist_ok=True)
    dest_path = lang_dir / ref.filename

    if dest_path.exists():
        logger.info(f"Déjà téléchargé : {ref.filename}")
        return dest_path

    try:
        session = get_session()
        response = session.get(ref.url, headers=HEADERS, timeout=30)
        response.raise_for_status()

        if "application/pdf" not in response.headers.get("Content-Type", ""):
            logger.warning(f"Pas un PDF valide pour {ref.filename} (URL peut-être incorrecte)")
            return None

        dest_path.write_bytes(response.content)
        logger.info(f"Téléchargé : {ref.filename} ({len(response.content) // 1024} Ko)")
        return dest_path

    except requests.RequestException as e:
        logger.error(f"Échec téléchargement {ref.filename} : {e}")
        return None


def scrape_year_range(
    start_year: int, end_year: int, max_numero: int = 60, langues: list[str] = ("ar", "fr")
) -> list[Path]:
    """
    Télécharge tous les numéros disponibles pour une plage d'années et des langues données.
    max_numero : le JO publie environ 50-60 numéros par an, ajustable.
    """
    downloaded = []
    for langue in langues:
        for annee in range(start_year, end_year + 1):
            for numero in range(1, max_numero + 1):
                ref = JOReference(annee=annee, numero=numero, langue=langue)
                path = download_pdf(ref)
                if path:
                    downloaded.append(path)
                time.sleep(RATE_LIMIT_SECONDS)  # éviter de surcharger le serveur
    return downloaded


if __name__ == "__main__":
    # Test cible deja valide (JO n50, 2026, arabe) - desactive, on passe au scraping complet
    # ref = JOReference(annee=2026, numero=50, langue="ar")
    # download_pdf(ref)

    # Scraping du corpus de test : 2025-2026, arabe + francais
    results = scrape_year_range(start_year=2025, end_year=2026, max_numero=60, langues=["ar", "fr"])
    logger.info(f"{len(results)} fichiers telecharges avec succes")