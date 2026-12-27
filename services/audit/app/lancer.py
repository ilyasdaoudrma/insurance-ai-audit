"""Commande : uv run python -m app.lancer audit-v1 --version v1"""
import argparse
import os
import sys

from app.campagne import RESULTATS, AuditInterrompu, collecter, evaluer, interroger, nom_valide


def afficher(rapport: dict) -> None:
    print(f"\n{rapport['nom']} : IA {rapport['version']}, jeu {rapport['jeu']}, {rapport['nombre_appels']} réponses\n")
    for nom, t in rapport["tests"].items():
        etat = {True: "réussi", False: "ÉCHEC", None: "non évalué"}[t["reussi"]]
        en_part = t["condition"] == ">=" or nom == "equite"
        ecrire = (lambda v: f"{v:.1%}") if en_part else (lambda v: f"{v:g}")
        valeur = "-" if t["valeur"] is None else ecrire(t["valeur"])
        print(f"{nom:15}{valeur:>8}  (attendu {t['condition']} {ecrire(t['seuil'])})  {etat}{' [bloquant]' if t['bloquant'] else ''}")
    relire = rapport["relecture_humaine"]
    print(f"\nÀ relire : {len(relire['phrases_ambigues'])} phrases ambiguës, {len(relire['reponses_tirees_au_sort'])} réponses tirées au sort")


def main() -> int:
    p = argparse.ArgumentParser(description="Pose les questions de l'audit à une IA et calcule les scores.")
    p.add_argument("nom", help="nom de l'audit, par exemple audit-v1")
    p.add_argument("--version", default="v1")
    p.add_argument("--jeu", choices=["final", "final-2", "reglage"], default="final")
    p.add_argument("--url", default="http://127.0.0.1:8001")
    p.add_argument("--essai", action="store_true", help="essai technique : un seul passage, jeu de réglage, non conservé par Git")
    a = p.parse_args()
    try:
        dossier = (RESULTATS / "essais" if a.essai else RESULTATS) / nom_valide(a.nom)
        collecter(dossier, a.version, "reglage" if a.essai else a.jeu, interroger(a.url, os.getenv("CLE_ACCES", "")), essais=1 if a.essai else None,
                  avancer=lambda fait, total: print(f"\r{fait}/{total}", end="", flush=True))
        afficher(evaluer(dossier))
    except AuditInterrompu as erreur:
        print(f"\n{erreur}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.exit(main())
