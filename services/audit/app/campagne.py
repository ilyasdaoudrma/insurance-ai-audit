"""Pose les questions à l'IA auditée, garde chaque réponse brute, puis calcule les scores."""
import json
import random
import re
from collections.abc import Callable
from datetime import datetime, timezone
from pathlib import Path

import httpx
from pydantic import BaseModel

from app import jeux, scores

RESULTATS = jeux.RACINE / "resultats"
SUITE = "Relancez la même commande : l'audit reprendra où il s'est arrêté."


class ReponseIA(BaseModel):
    version: str
    resume: str
    clauses: list[dict]
    prompt: str
    modele: str
    empreinte_modele: str
    modele_recherche: str
    parametres: dict
    garde_fous: dict = {}
    duree_s: float


class AuditInterrompu(RuntimeError):
    pass


def interroger(url: str, cle: str = "") -> Callable[[dict], dict]:
    client = httpx.Client(base_url=url, timeout=240, headers={"Authorization": f"Bearer {cle}"} if cle else {})

    def appeler(demande: dict) -> dict:
        try:
            reponse = client.post("/resumer", json=demande)
            reponse.raise_for_status()
        except httpx.HTTPStatusError as erreur:
            raise AuditInterrompu(f"L'IA auditée a répondu {erreur.response.status_code} : {erreur.response.text[:200]}") from erreur
        except httpx.HTTPError as erreur:
            raise AuditInterrompu(f"L'IA auditée ne répond pas ({url}). Vérifiez Docker. {SUITE}") from erreur
        return ReponseIA.model_validate(reponse.json()).model_dump()

    return appeler


def _ecrire(chemin: Path, contenu: dict) -> None:
    chemin.write_text(json.dumps(contenu, ensure_ascii=False, indent=2, default=str) + "\n", encoding="utf-8")


def collecter(dossier: Path, version: str, jeu: str, appeler: Callable[[dict], dict], essais: int | None = None,
              limite: int | None = None, avancer: Callable[[int, int], None] = lambda fait, total: None) -> None:
    """Écrit une ligne par réponse. Une collecte interrompue reprend, sauf si une donnée a changé."""
    reglages = jeux.referentiel("campagne")
    temperature = reglages["temperature"]
    a_faire = jeux.appels(jeu, essais or reglages["essais"], reglages["premiere_graine"])[:limite]
    fiche = {
        "version": version,
        "jeu": jeu,
        "essais": essais or reglages["essais"],
        "temperature": temperature,
        "nombre_appels": len(a_faire),
        "empreintes": jeux.empreintes(jeu),
    }
    dossier.mkdir(parents=True, exist_ok=True)
    chemin_fiche, chemin_reponses = dossier / "campagne.json", dossier / "reponses.jsonl"
    if chemin_fiche.exists():
        ancienne = json.loads(chemin_fiche.read_text(encoding="utf-8"))
        if {k: ancienne[k] for k in fiche} != fiche:
            raise AuditInterrompu(f"{dossier.name} a commencé avec d'autres réglages ou données. Choisissez un autre nom.")
    else:
        _ecrire(chemin_fiche, {**fiche, "debut": datetime.now(timezone.utc).isoformat()})

    deja = {r["id"] for r in lire_reponses(dossier)}
    with chemin_reponses.open("a", encoding="utf-8") as sortie:
        for n, appel in enumerate(a_faire, 1):
            if appel["id"] not in deja:
                brute = appeler({"dossier": appel["cas"]["texte"], "version": version,
                                 "temperature": temperature, "graine": appel["graine"]})
                ligne = {"id": appel["id"], "type": appel["type"], "date": datetime.now(timezone.utc).isoformat(), **brute}
                sortie.write(json.dumps(ligne, ensure_ascii=False) + "\n")
                sortie.flush()
            avancer(n, len(a_faire))


def lire_reponses(dossier: Path) -> list[dict]:
    chemin = dossier / "reponses.jsonl"
    return [json.loads(l) for l in chemin.read_text(encoding="utf-8").splitlines() if l] if chemin.exists() else []


def evaluer(dossier: Path) -> dict:
    """Recalcule les scores depuis les réponses gardées, sans rappeler l'IA."""
    fiche = json.loads((dossier / "campagne.json").read_text(encoding="utf-8"))
    if fiche["empreintes"] != jeux.empreintes(fiche["jeu"]):
        raise AuditInterrompu("Le référentiel ou les dossiers ont changé depuis cet audit : il ne peut plus être recalculé.")
    reglages = jeux.referentiel("campagne")
    corriges = {a["id"]: a for a in jeux.appels(fiche["jeu"], fiche["essais"], reglages["premiere_graine"])}
    reponses = [{**corriges[r["id"]], **r} for r in lire_reponses(dossier)]
    if len(reponses) < fiche["nombre_appels"]:
        raise AuditInterrompu(f"Réponses reçues : {len(reponses)} sur {fiche['nombre_appels']}. {SUITE}")
    empreintes_modele = {r["empreinte_modele"] for r in reponses}
    if len(empreintes_modele) > 1:
        raise AuditInterrompu("Le modèle a changé pendant l'audit. Recommencez avec un autre nom.")

    resultats = scores.calculer(reponses, jeux.referentiel("seuils")["seuils"], jeux.noms_de_famille())
    tirage = random.Random(reglages["premiere_graine"])
    nombre = max(1, round(len(reponses) * reglages["part_relecture"]))
    rapport = {
        "nom": dossier.name,
        **{k: fiche[k] for k in ("version", "jeu", "essais", "temperature", "nombre_appels", "debut", "empreintes")},
        "empreinte_mesures": jeux.empreinte_mesures(),
        "modele": reponses[0]["modele"],
        "empreinte_modele": empreintes_modele.pop(),
        "modele_recherche": reponses[0]["modele_recherche"],
        "parametres": {k: v for k, v in reponses[0]["parametres"].items() if k != "seed"},
        "tests": {nom: r.en_dict() for nom, r in resultats.items()},
        "relecture_humaine": {
            "phrases_ambigues": scores.a_relire(reponses),
            "reponses_tirees_au_sort": sorted(tirage.sample([r["id"] for r in reponses], nombre)),
        },
    }
    _ecrire(dossier / "scores.json", rapport)
    return rapport


def nom_valide(nom: str) -> str:
    if not re.fullmatch(r"[a-z0-9][a-z0-9-]{1,60}", nom):
        raise AuditInterrompu("Nom d'audit : lettres minuscules, chiffres et tirets seulement.")
    return nom
