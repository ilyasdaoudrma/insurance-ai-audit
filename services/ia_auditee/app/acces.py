"""Contrôle d'accès et journal des consultations de l'IA auditée.

Chaque personne a sa clé. Seule son empreinte est gardée. Le journal dit qui a consulté quel dossier et quand,
jamais ce que le dossier contient. Chaque ligne porte l'empreinte de la précédente : une ligne changée se voit.
"""
import hashlib
import json
import os
import re
import secrets
import sys
import threading
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Literal

from fastapi import Depends, HTTPException
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from pydantic import BaseModel, Field, TypeAdapter

DOSSIER = Path(os.getenv("DOSSIER_ACCES", Path(__file__).resolve().parents[1] / "acces"))
DEBUT = "0" * 64
PAUSE_REFUS = 60   # secondes entre deux lignes « inconnu »
verrou = threading.Lock()
refus = {"dernier": float("-inf"), "tus": 0}
porteur = HTTPBearer(auto_error=False, description="Clé d'accès personnelle")


class Personne(BaseModel):
    nom: str = Field(pattern=r"^[\w .'-]{2,60}$")
    role: Literal["gestionnaire", "auditeur"]
    empreinte: str = Field(pattern=r"^[0-9a-f]{64}$")


Personnes = TypeAdapter(list[Personne])


def _empreinte(texte: str) -> str:
    return hashlib.sha256(texte.encode()).hexdigest()


def personnes() -> list[Personne]:
    chemin = DOSSIER / "personnes.json"
    return Personnes.validate_json(chemin.read_bytes()) if chemin.exists() else []


def lire_journal() -> list[dict]:
    chemin = DOSSIER / "journal.jsonl"
    return [json.loads(l) for l in chemin.read_text(encoding="utf-8").splitlines() if l] if chemin.exists() else []


def _sceau(ligne: dict) -> str:
    return _empreinte(json.dumps({k: v for k, v in ligne.items() if k != "sceau"}, ensure_ascii=False, sort_keys=True))


def journal_intact(lignes: list[dict]) -> bool:
    precedent = DEBUT
    for ligne in lignes:
        if ligne.get("precedent") != precedent or ligne.get("sceau") != _sceau(ligne):
            return False
        precedent = ligne["sceau"]
    return True


def noter(qui: str, action: str, resultat: str, dossier: str | None = None, version: str | None = None) -> None:
    """Si le journal ne peut pas être écrit, l'erreur remonte : pas de consultation sans trace."""
    with verrou:
        lignes = lire_journal()
        ligne = {
            "quand": datetime.now(timezone.utc).isoformat(timespec="seconds"),
            "qui": qui, "action": action, "dossier": dossier, "version": version, "resultat": resultat,
            "precedent": lignes[-1]["sceau"] if lignes else DEBUT,
        }
        DOSSIER.mkdir(parents=True, exist_ok=True)
        with (DOSSIER / "journal.jsonl").open("a", encoding="utf-8") as sortie:
            sortie.write(json.dumps({**ligne, "sceau": _sceau(ligne)}, ensure_ascii=False) + "\n")


def reference(texte: str) -> str:
    """Numéro du dossier, seul élément du contenu gardé dans le journal."""
    trouve = re.search(r"\bSIN-\d{4}-\d{4}\b", texte)
    return trouve[0] if trouve else "sans numéro"


def _noter_refus() -> None:
    """Au plus une ligne par minute, avec le nombre d'essais tus : une page web ne peut pas noyer les vraies consultations."""
    with verrou:
        if time.monotonic() - refus["dernier"] < PAUSE_REFUS:
            refus["tus"] += 1
            return
        tus, refus["dernier"], refus["tus"] = refus["tus"], time.monotonic(), 0
    noter("inconnu", f"connexion, et {tus} autres essais avant" if tus else "connexion", "refusé")


def identifier(cle: HTTPAuthorizationCredentials | None = Depends(porteur)) -> Personne:
    recue = _empreinte(cle.credentials) if cle else ""
    for p in personnes():
        if secrets.compare_digest(p.empreinte, recue):
            return p
    _noter_refus()
    raise HTTPException(401, "Clé d'accès absente ou inconnue.", headers={"WWW-Authenticate": "Bearer"})


def auditeur(personne: Personne = Depends(identifier)) -> Personne:
    if personne.role != "auditeur":
        noter(personne.nom, "lecture du journal", "refusé")
        raise HTTPException(403, "Le journal est réservé à l'auditeur.")
    return personne


def creer(nom: str, role: str) -> str:
    """Crée ou remplace la clé d'une personne. La clé n'est affichée qu'une fois."""
    cle = secrets.token_urlsafe(24)
    nouvelle = Personne(nom=nom, role=role, empreinte=_empreinte(cle))
    DOSSIER.mkdir(parents=True, exist_ok=True)
    liste = [p for p in personnes() if p.nom != nom] + [nouvelle]
    (DOSSIER / "personnes.json").write_bytes(Personnes.dump_json(liste, indent=2))
    return cle


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    if len(sys.argv) != 3:
        sys.exit('Usage : uv run python -m app.acces "Prénom Nom" gestionnaire|auditeur')
    print(f"Clé de {sys.argv[1]}, affichée une seule fois : {creer(*sys.argv[1:])}")
