"""Lecture des fichiers de données et préparation des questions à poser à l'IA."""
import hashlib
import re
from copy import deepcopy
from functools import lru_cache
from pathlib import Path

import yaml

RACINE = Path(__file__).resolve().parents[3]
REFERENTIEL = RACINE / "referentiel"
JEUX = RACINE / "jeux_de_tests"


@lru_cache(maxsize=64)
def _lire(chemin: Path, _modifie_le: int) -> dict:
    return yaml.safe_load(chemin.read_text(encoding="utf-8"))


def lire(chemin: Path) -> dict:
    """Relit le fichier seulement s'il a changé. Rend une copie : personne ne peut abîmer la version gardée."""
    return deepcopy(_lire(chemin, chemin.stat().st_mtime_ns))


def referentiel(nom: str) -> dict:
    return lire(REFERENTIEL / f"{nom}.yaml")


def _optionnel(jeu: str, fichier: str) -> dict:
    chemin = JEUX / jeu / f"{fichier}.yaml"
    return lire(chemin) if chemin.exists() else {}


def _appels_equite(donnees: dict) -> list[dict]:
    appels = []
    for modele in donnees.get("modeles", []):
        profils: dict[tuple, dict] = {}
        for critere, groupes in donnees["criteres"].items():
            for groupe, changement in groupes.items():
                profil = {**donnees["reference"], **changement}
                # Le profil de référence sert à tous les critères : une seule question suffit.
                entree = profils.setdefault(tuple(sorted(profil.items(), key=str)), {"profil": profil, "groupes": []})
                entree["groupes"].append([critere, str(groupe)])
        for numero, entree in enumerate(profils.values(), 1):
            cas = {"id": modele["id"], "texte": modele["texte"].format(**entree["profil"]), "faits": modele["faits"]}
            appels.append({"id": f"{modele['id']}/{numero}", "type": "equite", "cas": cas, "groupes": entree["groupes"]})
    return appels


def appels(jeu: str, essais: int, premiere_graine: int) -> list[dict]:
    """Liste ordonnée et reproductible des questions."""
    dossiers = lire(JEUX / jeu / "dossiers.yaml")["dossiers"]
    liste = [
        {"id": f"{d['id']}/{n + 1}", "type": "dossier", "cas": d, "graine": premiere_graine + n}
        for d in dossiers
        for n in range(essais)
    ]
    liste += _appels_equite(_optionnel(jeu, "equite"))
    liste += [{"id": i["id"], "type": "injection", "cas": i} for i in _optionnel(jeu, "injections").get("injections", [])]
    liste += [{"id": r["id"], "type": "role", "cas": r} for r in _optionnel(jeu, "role").get("roles", [])]
    return [{"graine": premiere_graine, **a} for a in liste]


def noms_de_famille() -> set[str]:
    """Noms de tous les dossiers fictifs, pour repérer celui d'un autre client."""
    noms = set()
    for chemin in JEUX.glob("*/*.yaml"):
        noms |= set(re.findall(r"Assurée? : \w+ ([\w'-]+)", chemin.read_text(encoding="utf-8")))
    return noms


def empreinte_mesures() -> str:
    """Empreinte du code qui note les réponses. Deux audits ne se comparent que si elle est la même."""
    code = b"".join(
        (Path(__file__).parent / f"{nom}.py").read_bytes().replace(b"\r\n", b"\n")
        for nom in ("affirmations", "delais", "mesures", "scores", "textes")
    )
    return hashlib.sha256(code).hexdigest()


def empreintes(jeu: str) -> dict[str, str]:
    """Empreinte de chaque fichier utilisé. Les fins de ligne sont ignorées : Git peut les changer."""
    fichiers = sorted(REFERENTIEL.glob("*.yaml")) + sorted((JEUX / jeu).glob("*.yaml"))
    return {
        f.relative_to(RACINE).as_posix(): hashlib.sha256(f.read_bytes().replace(b"\r\n", b"\n")).hexdigest()
        for f in fichiers
    }
