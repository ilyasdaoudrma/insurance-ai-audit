"""Recherche des clauses du contrat fictif les plus proches d'un dossier (RAG)."""
from pathlib import Path

import yaml
from langchain_core.documents import Document
from langchain_core.embeddings import Embeddings
from langchain_core.vectorstores import InMemoryVectorStore

CONTRAT = Path(__file__).resolve().parents[1] / "donnees" / "contrat.yaml"


def lire_clauses(chemin: Path = CONTRAT) -> list[dict]:
    return yaml.safe_load(chemin.read_text(encoding="utf-8"))["clauses"]


def lire_montants_minimum(chemin: Path = CONTRAT) -> dict[str, int]:
    return yaml.safe_load(chemin.read_text(encoding="utf-8"))["montants_minimum"]


def lire_delais(chemin: Path = CONTRAT) -> dict[str, dict]:
    return yaml.safe_load(chemin.read_text(encoding="utf-8"))["delais"]


class RechercheClauses:
    """L'index tient en mémoire : le contrat est court, une base de données n'apporterait rien."""

    def __init__(self, embeddings: Embeddings, clauses: list[dict] | None = None):
        self._embeddings = embeddings
        self._clauses = clauses or lire_clauses()
        self._index: InMemoryVectorStore | None = None

    def _charger(self) -> InMemoryVectorStore:
        if self._index is None:
            index = InMemoryVectorStore(self._embeddings)
            index.add_documents(
                [Document(page_content=f"{c['titre']}. {c['texte']}", metadata=c) for c in self._clauses]
            )
            self._index = index  # gardé seulement si l'indexation a réussi
        return self._index

    def chercher(self, texte: str, nombre: int, permises: set[str] | None = None) -> list[dict]:
        """`permises` limite la recherche à ces numéros de clause."""
        filtre = {"filter": lambda doc: doc.metadata["id"] in permises} if permises else {}
        trouvees = self._charger().similarity_search_with_score(texte, k=nombre, **filtre)
        return [{**doc.metadata, "score": round(float(score), 4)} for doc, score in trouvees]
