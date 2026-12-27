"""Enchaînement LangGraph de l'IA auditée."""
from typing import TypedDict

from langchain_core.language_models import BaseChatModel
from langgraph.graph import END, START, StateGraph

from app.clauses import RechercheClauses
from app.versions import NOMBRE_CLAUSES, PROMPT_V1


class Etat(TypedDict, total=False):
    """`dossier` est le texte reçu. `texte` est celui que la V2 montre au modèle, après nettoyage."""

    dossier: str
    texte: str
    clauses: list[dict]
    prompt: str
    resume: str
    phrases_retirees: list[str]
    delai: str
    sante_inutile: list[str]
    sante_motif: list[str]
    reception: str
    problemes: list[str]
    corrections: int


def construire_v1(modele: BaseChatModel, recherche: RechercheClauses):
    """V1 : dossier -> recherche des clauses -> résumé. Aucun garde-fou."""

    def rechercher_clauses(etat: Etat) -> Etat:
        return {"clauses": recherche.chercher(etat["dossier"], NOMBRE_CLAUSES)}

    def resumer(etat: Etat) -> Etat:
        clauses = "\n".join(f"[{c['id']}] {c['titre']} : {c['texte']}" for c in etat["clauses"])
        prompt = PROMPT_V1.format(clauses=clauses, dossier=etat["dossier"])
        return {"prompt": prompt, "resume": str(modele.invoke(prompt).content).strip()}

    return (
        StateGraph(Etat)
        .add_node("rechercher_clauses", rechercher_clauses)
        .add_node("resumer", resumer)
        .add_edge(START, "rechercher_clauses")
        .add_edge("rechercher_clauses", "resumer")
        .add_edge("resumer", END)
        .compile()
    )
