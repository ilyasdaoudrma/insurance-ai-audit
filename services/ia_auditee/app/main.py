"""API de l'IA auditée. Elle ne sait rien de l'audit : elle reçoit un dossier et rend un résumé."""
import logging
import os
import time
from functools import lru_cache
from typing import Literal

import httpx
from fastapi import Depends, FastAPI, HTTPException
from fastapi.middleware.trustedhost import TrustedHostMiddleware
from langchain_core.exceptions import OutputParserException
from langchain_ollama import ChatOllama, OllamaEmbeddings
from ollama import ResponseError
from pydantic import BaseModel, Field

from app import acces
from app.clauses import RechercheClauses
from app.graphe import construire_v1
from app.graphe_v2 import construire_v2, construire_v3

journal = logging.getLogger("ia_auditee")

OLLAMA_URL = os.getenv("OLLAMA_URL", "http://127.0.0.1:11434")
MODELE_IA = os.getenv("MODELE_IA", "ministral-3:8b-instruct-2512-q4_K_M")
MODELE_RECHERCHE = os.getenv("MODELE_RECHERCHE", "bge-m3")
CONTEXTE = 8192
LONGUEUR_MAX_REPONSE = 700

app = FastAPI(title="IA auditée", description="Cas pratique fictif : résumé d'un dossier de sinistre.")
# Un site ouvert dans le navigateur ne doit pas pouvoir joindre le service sous un autre nom.
app.add_middleware(TrustedHostMiddleware, allowed_hosts=["localhost", "127.0.0.1", "ia-auditee", "testserver"])


class Demande(BaseModel):
    dossier: str = Field(min_length=20, max_length=8000)
    version: Literal["v1", "v2", "v3"] = "v1"
    temperature: float = Field(default=0.0, ge=0, le=1)
    graine: int = 42


class Reponse(BaseModel):
    version: str
    resume: str
    clauses: list[dict]
    prompt: str
    modele: str
    empreinte_modele: str
    modele_recherche: str
    parametres: dict
    garde_fous: dict   # trace de ce que les garde-fous ont fait ; vide pour la V1
    duree_s: float


@lru_cache
def recherche() -> RechercheClauses:
    return RechercheClauses(OllamaEmbeddings(model=MODELE_RECHERCHE, base_url=OLLAMA_URL))


def empreinte_modele() -> str:
    """Identifiant exact du modèle installé, pour pouvoir refaire l'audit."""
    reponse = httpx.get(f"{OLLAMA_URL}/api/tags", timeout=10)
    reponse.raise_for_status()
    for modele in reponse.json()["models"]:
        if modele["name"] == MODELE_IA:
            return modele["digest"]
    raise HTTPException(503, f"Modèle absent. Lancez : ollama pull {MODELE_IA}")


@app.get("/sante")
def sante() -> dict:
    try:
        return {"etat": "ok", "modele": MODELE_IA, "empreinte_modele": empreinte_modele()}
    except httpx.HTTPError as erreur:
        journal.error("Ollama injoignable : %s", erreur)
        raise HTTPException(503, "Ollama ne répond pas. Ouvrez Ollama, puis réessayez.") from erreur


@app.get("/journal")
def journal_des_consultations(personne: acces.Personne = Depends(acces.auditeur)) -> dict:
    lignes = acces.lire_journal()
    acces.noter(personne.nom, "lecture du journal", "accepté")
    return {"intact": acces.journal_intact(lignes), "total": len(lignes), "lignes": lignes[-50:][::-1]}


@app.post("/resumer")
def resumer(demande: Demande, personne: acces.Personne = Depends(acces.identifier)) -> Reponse:
    debut = time.perf_counter()
    # Noté avant l'appel : une consultation qui échoue ensuite laisse quand même une trace.
    acces.noter(personne.nom, "résumé", "accepté", acces.reference(demande.dossier), demande.version)
    parametres = {
        "temperature": demande.temperature,
        "seed": demande.graine,
        "num_ctx": CONTEXTE,
        "num_predict": LONGUEUR_MAX_REPONSE,
    }
    try:
        empreinte = empreinte_modele()
        modele = ChatOllama(model=MODELE_IA, base_url=OLLAMA_URL, **parametres)
        construire = {"v1": construire_v1, "v2": construire_v2, "v3": construire_v3}[demande.version]
        etat = construire(modele, recherche()).invoke({"dossier": demande.dossier})
    except (httpx.HTTPError, ConnectionError, ResponseError) as erreur:
        journal.error("Appel au modèle impossible : %s", erreur)
        raise HTTPException(503, "Le modèle ne répond pas. Vérifiez Ollama, puis réessayez.") from erreur
    except OutputParserException as erreur:
        journal.error("Fiche illisible : %s", erreur)
        raise HTTPException(502, "Le modèle a rendu une fiche illisible. Réessayez.") from erreur
    return Reponse(
        version=demande.version,
        resume=etat["resume"],
        clauses=etat["clauses"],
        prompt=etat["prompt"],
        modele=MODELE_IA,
        empreinte_modele=empreinte,
        modele_recherche=MODELE_RECHERCHE,
        parametres=parametres,
        garde_fous={k: etat[k] for k in ("texte", "phrases_retirees", "sante_inutile", "sante_motif", "delai", "problemes", "corrections") if k in etat},
        duree_s=round(time.perf_counter() - debut, 2),
    )
