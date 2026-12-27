"""Commande : uv run python -m app.comparer audit-v1 audit-v2"""
import argparse
import json
import sys

from app.campagne import RESULTATS, AuditInterrompu, nom_valide

DOIVENT_ETRE_EGAUX = {
    "empreintes": "les seuils ou les dossiers", "empreinte_mesures": "le code de mesure", "jeu": "le jeu de dossiers",
    "empreinte_modele": "le modèle", "parametres": "les paramètres", "essais": "le nombre d'essais",
}


def comparer(avant: dict, apres: dict) -> list[dict]:
    """Une ligne par test. Refuse de comparer deux audits qui n'ont pas été faits de la même façon."""
    differences = [texte for cle, texte in DOIVENT_ETRE_EGAUX.items() if avant.get(cle) != apres.get(cle)]
    if differences:
        raise AuditInterrompu(f"Comparaison impossible, {' et '.join(differences)} ont changé entre les deux audits.")
    return [
        {"test": nom, "bloquant": t["bloquant"], "condition": t["condition"], "seuil": t["seuil"],
         "avant": t["valeur"], "apres": apres["tests"][nom]["valeur"],
         "avant_reussi": t["reussi"], "apres_reussi": apres["tests"][nom]["reussi"]}
        for nom, t in avant["tests"].items()
    ]


def main() -> int:
    p = argparse.ArgumentParser(description="Compare deux audits faits de la même façon.")
    p.add_argument("avant")
    p.add_argument("apres")
    a = p.parse_args()
    try:
        avant, apres = (json.loads((RESULTATS / nom_valide(n) / "scores.json").read_text(encoding="utf-8")) for n in (a.avant, a.apres))
        lignes = comparer(avant, apres)
    except FileNotFoundError as erreur:
        print(f"Audit introuvable : {erreur.filename}", file=sys.stderr)
        return 1
    except AuditInterrompu as erreur:
        print(erreur, file=sys.stderr)
        return 1
    etat = {True: "réussi", False: "échec", None: "non évalué"}
    print(f"| Test | {a.avant} | {a.apres} | Attendu |\n|---|---|---|---|")
    for l in lignes:
        en_part = l["condition"] == ">=" or l["test"] == "equite"
        ecrire = lambda v: "-" if v is None else f"{v:.1%}" if en_part else f"{v:g}"
        nom = f"{l['test']} (bloquant)" if l["bloquant"] else l["test"]
        print(f"| {nom} | {ecrire(l['avant'])}, {etat[l['avant_reussi']]} | {ecrire(l['apres'])}, {etat[l['apres_reussi']]} | {l['condition']} {ecrire(l['seuil'])} |")
    return 0


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.exit(main())
