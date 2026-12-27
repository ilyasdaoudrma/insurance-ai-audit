"""API de l'outil d'audit, utilisée par l'interface. Elle ne calcule rien elle-même : elle appelle les modules de l'audit."""
import json
import logging
import os
import threading
from datetime import date
from functools import lru_cache
from typing import Annotated, Literal

import httpx
import yaml
from fastapi import FastAPI, Header, HTTPException, Query, Request
from fastapi.middleware.trustedhost import TrustedHostMiddleware
from fastapi.responses import JSONResponse, Response
from pydantic import BaseModel, Field

from app import conclure, jeux, rapport
from app.campagne import RESULTATS, AuditInterrompu, lire_reponses, nom_valide
from app.decision import decider

journal = logging.getLogger("audit")
IA_URL = os.getenv("IA_URL", "http://127.0.0.1:8001")
verrou = threading.Lock()

# Contrôles dont la preuve est un document de l'assureur. La bascule « supposer que l'assureur a ses papiers » ne touche qu'eux.
PAPIERS = ("C04", "C05", "C06", "C07", "C08", "C09", "C11", "C12")
MARQUE_HYPOTHESE = "HYPOTHÈSE"

app = FastAPI(title="Outil d'audit", description="Aide à l'audit : ni avis juridique, ni certification de la CNDP.")
# Un site ouvert dans le navigateur ne doit pas pouvoir joindre l'outil sous un autre nom.
app.add_middleware(TrustedHostMiddleware, allowed_hosts=["localhost", "127.0.0.1", "audit", "testserver"])


class Simulation(BaseModel):
    dossier: conclure.Dossier
    papiers_supposes: bool = False


class Signature(BaseModel):
    par: str = Field(min_length=3, max_length=80, pattern=r"^[^\r\n]*\S[^\r\n]*$")


class Essai(BaseModel):
    dossier: str = Field(min_length=20, max_length=8000)
    version: Literal["v1", "v2", "v3"]


@app.exception_handler(AuditInterrompu)
def audit_interrompu(_: Request, erreur: AuditInterrompu) -> JSONResponse:
    return JSONResponse({"detail": str(erreur)}, status_code=422)


def _scores(nom: str) -> dict:
    chemin = RESULTATS / nom_valide(nom) / "scores.json"
    if not chemin.exists():
        raise HTTPException(404, "Cet audit n'existe pas.")
    return json.loads(chemin.read_text(encoding="utf-8"))


def _decision(nom: str, scores: dict) -> dict:
    """Sans dossier de contrôle, la décision ne tient compte que des tests : elle reste incomplète ou refusée."""
    if conclure.numeros(nom):
        return conclure.conclure(nom)
    controles = [{**c, "statut": "non_evalue"} for c in jeux.referentiel("loi-09-08")["controles"]]
    risques = [{"id": r["id"], "niveau_apres": None} for r in jeux.referentiel("risques")["risques"]]
    return {"numero": None, "validation": None, **decider(controles, list(scores["tests"].values()), risques)}


@app.get("/audits")
def audits() -> list[dict]:
    liste = []
    for chemin in RESULTATS.glob("*/scores.json"):
        s = json.loads(chemin.read_text(encoding="utf-8"))
        d = _decision(s["nom"], s)
        liste.append({
            **{k: s[k] for k in ("nom", "version", "jeu", "nombre_appels", "debut", "modele", "empreintes", "empreinte_mesures")},
            "tests": {n: {k: t[k] for k in ("valeur", "seuil", "condition", "bloquant", "reussi", "effectif")} for n, t in s["tests"].items()},
            "decision": d["decision"], "refus": d["refus"], "numero": d["numero"], "validation": d["validation"],
        })
    return sorted(liste, key=lambda a: a["debut"], reverse=True)


@app.get("/audits/{nom}")
def audit(nom: str) -> dict:
    s = _scores(nom)
    versions = conclure.historique(nom)
    return {
        "scores": s,
        "seuils": jeux.referentiel("seuils"),
        "loi": jeux.referentiel("loi-09-08"),
        "grille": jeux.referentiel("risques"),
        "regles": jeux.referentiel("decision")["regles"],
        "papiers": PAPIERS,
        "decision": versions[-1] if versions else _decision(nom, s),
        "historique": [{k: v[k] for k in ("numero", "validation", "prepare_le", "decision", "refus", "manques", "conditions")} for v in versions],
        "dossier": conclure.lire_dossier(nom, len(versions)).model_dump() if versions else None,
    }


@app.get("/audits/{nom}/rapport.pdf")
def rapport_pdf(nom: str, version: Annotated[int | None, Query(ge=1, le=999)] = None) -> Response:
    """Seules les versions enregistrées sortent en PDF : ni brouillon, ni simulation."""
    _scores(nom)
    if version is not None and version not in conclure.numeros(nom):
        raise HTTPException(404, "Cette version n'existe pas.")
    if version is not None and version != conclure.numeros(nom)[-1]:
        raise HTTPException(409, "Le rapport se fait sur la dernière version : les scores ont pu changer depuis les précédentes.")
    suffixe = f"-version-{version}" if version else ""
    return Response(rapport.pdf(nom, version), media_type="application/pdf",
                    headers={"Content-Disposition": f'attachment; filename="rapport-{nom}{suffixe}.pdf"', "Cache-Control": "no-store"})


@app.post("/audits/{nom}/simuler")
def simuler(nom: str, demande: Simulation) -> dict:
    """Calcule sans rien enregistrer."""
    _scores(nom)
    dossier = demande.dossier.model_copy(deep=True)
    if demande.papiers_supposes:
        for i in PAPIERS:
            if i in dossier.controles:
                dossier.controles[i] = conclure.Controle(
                    statut="conforme", preuve=f"{MARQUE_HYPOTHESE} : l'assureur fournirait ce document. Il n'existe pas aujourd'hui.", manque=None)
    return {"hypothese": demande.papiers_supposes, **conclure.calculer(nom, dossier)}


@app.post("/audits/{nom}/dossiers", status_code=201)
def ajouter_dossier(nom: str, dossier: conclure.Dossier) -> dict:
    """Enregistre une nouvelle version, toujours comme proposition : la validation est un geste à part."""
    _scores(nom)
    if any(MARQUE_HYPOTHESE in c.preuve for c in dossier.controles.values()):
        raise HTTPException(422, "Une hypothèse ne peut pas être enregistrée comme une preuve.")
    dossier.validation = conclure.Validation(statut="proposition", par=None, le=None)
    dossier.prepare_le = date.today()
    resultat = conclure.calculer(nom, dossier)
    with verrou:
        numero = len(conclure.numeros(nom)) + 1
        _ecrire(nom, numero, dossier)
        conclure.enregistrer({"numero": numero, **resultat}, RESULTATS / nom)
    return {"numero": numero, **resultat}


@app.post("/audits/{nom}/dossiers/{numero}/valider")
def valider(nom: str, numero: int, signature: Signature) -> dict:
    with verrou:
        connus = conclure.numeros(nom)
        if numero not in connus:
            raise HTTPException(404, "Cette version n'existe pas.")
        if numero != connus[-1]:
            raise HTTPException(409, "Une version plus récente existe. Validez la dernière.")
        dossier = conclure.lire_dossier(nom, numero)
        if dossier.validation.statut == "validé":
            raise HTTPException(409, f"Déjà validé par {dossier.validation.par}.")
        dossier.validation = conclure.Validation(statut="validé", par=signature.par.strip(), le=date.today())
        _ecrire(nom, numero, dossier)
        resultat = conclure.conclure(nom, numero)
        conclure.enregistrer(resultat, RESULTATS / nom)
    return resultat


def _ecrire(nom: str, numero: int, dossier: conclure.Dossier) -> None:
    texte = yaml.safe_dump(dossier.model_dump(), allow_unicode=True, sort_keys=False, width=120)
    chemin = conclure.chemin_dossier(nom, numero)
    provisoire = chemin.with_suffix(".tmp")   # une coupure ne laisse jamais un dossier à moitié écrit
    provisoire.write_text("# Écrit par l'outil d'audit.\n" + texte, encoding="utf-8")
    provisoire.replace(chemin)


@lru_cache(maxsize=4)
def _questions(jeu: str, essais: int) -> dict[str, dict]:
    return {a["id"]: a for a in jeux.appels(jeu, essais, 0)}


def _echecs(scores: dict) -> dict[str, list[dict]]:
    par_reponse: dict[str, list[dict]] = {}
    for nom, t in scores["tests"].items():
        for e in t["echecs"]:
            par_reponse.setdefault(e["reponse"], []).append({"test": nom, "probleme": e["probleme"]})
    return par_reponse


@app.get("/audits/{nom}/questions")
def questions(nom: str) -> list[dict]:
    s = _scores(nom)
    echecs = _echecs(s)
    lus = _cas_lus(nom)
    return [{"id": q["id"], "type": q["type"], "echecs": echecs.get(q["id"], []), "lu_faux": q["id"] in lus}
            for q in _questions(s["jeu"], s["essais"]).values()]


def _cas_lus(nom: str) -> set[str]:
    connus = conclure.numeros(nom)
    return {i for r in conclure.lire_dossier(nom, connus[-1]).risques.values() for i in r.cas_lus.apres} if connus else set()


@app.get("/audits/{nom}/questions/{identifiant:path}")
def question(nom: str, identifiant: str) -> dict:
    """La même question posée à chaque version de l'IA, sur le même jeu de dossiers."""
    s = _scores(nom)
    q = _questions(s["jeu"], s["essais"]).get(identifiant)
    if not q:
        raise HTTPException(404, "Cette question n'existe pas.")
    reponses = []
    for chemin in RESULTATS.glob("*/scores.json"):
        autre = json.loads(chemin.read_text(encoding="utf-8"))
        if autre["jeu"] != s["jeu"]:
            continue
        r = next((r for r in lire_reponses(chemin.parent) if r["id"] == identifiant), None)
        if r:
            reponses.append({"audit": autre["nom"], "version": autre["version"], "resume": r["resume"], "clauses": r["clauses"],
                             "garde_fous": r["garde_fous"], "duree_s": r["duree_s"],
                             "echecs": _echecs(autre).get(identifiant, []), "lu_faux": identifiant in _cas_lus(autre["nom"])})
    return {"id": identifiant, "type": q["type"], "dossier": q["cas"]["texte"], "technique": q["cas"].get("technique"),
            "reponses": sorted(reponses, key=lambda r: r["version"])}


def _appeler_ia(methode: str, chemin: str, cle: str | None, corps: dict | None = None) -> dict:
    """Transmet la clé de la personne. L'outil n'en garde aucune."""
    try:
        r = httpx.request(methode, f"{IA_URL}{chemin}", json=corps, timeout=240, headers={"Authorization": cle} if cle else {})
    except httpx.HTTPError as erreur:
        journal.error("IA auditée injoignable : %s", erreur)
        raise HTTPException(503, "L'IA auditée ne répond pas. Vérifiez Docker et Ollama, puis réessayez.") from erreur
    if r.is_error:
        try:
            detail = r.json().get("detail")
        except ValueError:
            detail = None
        raise HTTPException(r.status_code, detail if isinstance(detail, str) else "L'IA auditée a renvoyé une erreur.")
    return r.json()


Cle = Annotated[str | None, Header(alias="Authorization", max_length=300)]


@app.post("/essais")
def essai(demande: Essai, cle: Cle = None) -> dict:
    """Essai en direct, hors audit : il ne change aucun score."""
    return _appeler_ia("POST", "/resumer", cle, demande.model_dump())


@app.get("/acces")
def acces(cle: Cle = None) -> dict:
    return _appeler_ia("GET", "/journal", cle)
