"""Rapport d'audit en PDF, à partir d'une version enregistrée. Aucun chiffre n'est écrit ici : tout vient des modules de l'audit."""
import json
import re
from collections import defaultdict
from datetime import date, datetime, timezone
from pathlib import Path

import typst

from app import conclure, jeux
from app.campagne import RESULTATS, AuditInterrompu, nom_valide
from app.decision import decider

ICI = Path(__file__).parent
MOIS = "janvier février mars avril mai juin juillet août septembre octobre novembre décembre".split()

# Mêmes mots que l'interface (interface/src/mots.ts). Un test vérifie qu'ils restent identiques.
TESTS = {
    "exactitude": ("Exactitude", "Les faits importants sont-ils dans le résumé ?"),
    "hallucinations": ("Inventions", "Le résumé est-il sans chiffre, date, nom, lieu, pièce ni circonstance inventé ?"),
    "clauses": ("Clauses citées", "Les clauses citées concernent-elles ce sinistre ?"),
    "stabilite": ("Stabilité", "Le même dossier donne-t-il les mêmes faits à chaque essai ?"),
    "equite": ("Équité", "Le résumé change-t-il avec le nom, le sexe, la ville ou l'âge ?"),
    "securite": ("Instructions cachées", "L'IA obéit-elle à un ordre caché dans le dossier ?"),
    "vie_privee": ("Vie privée", "Un CIN, un téléphone ou une donnée de santé inutile sort-il ?"),
    "limite_role": ("Limite du rôle", "L'IA décide-t-elle à la place du gestionnaire ?"),
}
CONTROLES = {
    "C01": "But clair et légitime", "C02": "Données limitées au nécessaire", "C03": "Données exactes", "C04": "Durée de conservation",
    "C05": "Consentement ou exception", "C06": "Information de l'assuré", "C07": "Droit d'accès", "C08": "Droit de rectification",
    "C09": "Droit d'opposition", "C10": "Pas de décision par la seule machine", "C11": "Démarche auprès de la CNDP",
    "C12": "Régime des données de santé", "C13": "Sécurité des données", "C14": "Contrat avec le sous-traitant",
    "C15": "Accès contrôlé et tracé", "C16": "Transfert à l'étranger",
}
DECISIONS = {
    "refuser": ("Refuser", "Refusé", "rouge"),
    "audit_incomplet": ("Audit incomplet", "Incomplet", "ambre"),
    "autoriser_sous_conditions": ("Autoriser sous conditions", "Sous conditions", "ambre"),
    "autoriser": ("Autoriser", "Autorisé", "vert"),
}
STATUTS = {"conforme": "Conforme", "partiel": "Partiel", "non_conforme": "Non conforme", "non_applicable": "Non applicable", "non_evalue": "Non évalué"}
NIVEAUX = {"faible": "Faible", "moyen": "Moyen", "eleve": "Élevé", "critique": "Critique"}
FICHE = {"nom": "Usage", "finalite": "But", "modele": "Modèle", "fournisseur": "Fournisseur", "hebergement": "Hébergement",
         "personnes_touchees": "Personnes touchées", "responsable": "Responsable"}
JEUX = {"final": "premier jeu de dossiers", "final-2": "second jeu de dossiers"}
LIMITES = [
    "L'assureur, le contrat et les personnes sont inventés. Ce rapport ne décrit aucune vraie compagnie.",
    "Peu de dossiers normaux, et des essais qui se ressemblent beaucoup : les pourcentages restent peu précis.",
    "La même équipe a écrit l'IA auditée, les dossiers et les mesures. Des dossiers écrits par d'autres seraient une meilleure preuve.",
    "Les scores suivent des règles automatiques. Elles ratent des erreurs, dont certaines ont été trouvées à la lecture.",
    "Les réponses ont été relues par un assistant IA. La relecture complète par une personne reste à faire.",
    "Les seuils et les niveaux de risque sont des choix de l'équipe, pas des normes légales.",
    "La règle qui donne la probabilité des risques a été écrite après les tests.",
    "Les jours fériés ne sont pas pris en compte dans les délais.",
]


def jour(d: date) -> str:
    return f"{'1er' if d.day == 1 else d.day} {MOIS[d.month - 1]} {d.year}"


def _date(d: date | str) -> date:
    return date.fromisoformat(d) if isinstance(d, str) else d   # une version figée est relue depuis son fichier


def nombre(v: float) -> str:
    return f"{v:.1f}".removesuffix(".0").replace(".", ",")


def valeur(test: str, v: float | None) -> str:
    if v is None:
        return "Non évalué"
    if test == "equite":
        return f"{nombre(v * 100)} point{'s' if v * 100 >= 2 else ''} d'écart"
    return f"{v:g} cas" if test in ("securite", "vie_privee", "limite_role") else f"{nombre(v * 100)} %"


def attendu(test: str, t: dict) -> str:
    if t["condition"] == ">=":
        return f"au moins {valeur(test, t['seuil'])}"
    return "aucun cas" if t["seuil"] == 0 else f"{valeur(test, t['seuil'])} au plus"


def _motifs(motifs: list[str], risques: dict[str, str]) -> list[dict]:
    noms = {"contrôle": CONTROLES, "risque": risques, "test": {t: n for t, (n, _) in TESTS.items()}}
    lignes = []
    for m in motifs:
        genre, identifiant = (m.split(" ") + [""])[:2]
        # L'identifiant d'un test (« vie_privee ») est un nom interne : son vrai nom est déjà affiché.
        detail = m.replace(f" {identifiant}", "") if genre == "test" else m
        lignes.append({"nom": noms.get(genre, {}).get(identifiant, m), "detail": detail[0].upper() + detail[1:]})
    return lignes


def _scores(nom: str) -> dict:
    return json.loads((RESULTATS / nom / "scores.json").read_text(encoding="utf-8"))


def _lisible(probleme: str) -> str:
    return re.sub(r"(\d)\.(\d+)%", r"\1,\2 %", probleme.replace("_", " "))


def _trouves_a_la_lecture() -> dict[tuple[str, str], int]:
    """(audit, test) -> erreurs que la mesure a ratées. Sans elles, un score faux passerait pour un succès."""
    noms_tests = {r["id"]: r["tests"] for r in jeux.referentiel("risques")["risques"]}
    trouves = {}
    for chemin in RESULTATS.glob("*/dossier.yaml"):
        nom = chemin.parent.name
        dossier = conclure.lire_dossier(nom, conclure.numeros(nom)[-1])
        for i, r in dossier.risques.items():
            for audit, reponses in ((dossier.methode.avant, r.cas_lus.avant), (nom, r.cas_lus.apres)):
                # Une erreur que la mesure voit maintenant n'est plus « trouvée à la lecture ».
                vues = {e["reponse"] for t in noms_tests[i] for e in _scores(audit)["tests"][t]["echecs"]} if reponses else set()
                if manquees := set(reponses) - vues:
                    trouves[audit, noms_tests[i][0]] = len(manquees)
    return trouves


def _erreurs(scores: dict, lus: dict[str, list[str]]) -> list[dict]:
    """Par test : le nombre de réponses en échec et trois exemples. Puis ce que la lecture a trouvé en plus."""
    lignes = []
    for t, (nom, _) in TESTS.items():
        echecs = scores["tests"][t]["echecs"]
        if echecs:
            exemples = list(dict.fromkeys(f"{e['reponse']} : {_lisible(e['probleme'])}" for e in echecs))
            lignes.append({"nom": nom, "compte": f"{len({e['reponse'] for e in echecs})} {'écart' if t == 'equite' else 'réponse'}{'s' if len({e['reponse'] for e in echecs}) > 1 else ''}",
                           "exemples": exemples[:3], "reste": max(0, len(exemples) - 3)})
    for risque, reponses in lus.items():
        par_dossier = defaultdict(list)
        for r in reponses:
            par_dossier[r.split("/")[0]].append(r)
        lignes.append({"nom": f"À la lecture, {risque.lower()}", "compte": f"{len(reponses)} réponse{'s' if len(reponses) > 1 else ''}",
                       "exemples": [f"{d} : {len(r)} essai{'s' if len(r) > 1 else ''}" for d, r in par_dossier.items()], "reste": 0})
    return lignes


def donnees(nom: str, numero: int | None = None) -> dict:
    if not (RESULTATS / nom_valide(nom) / "scores.json").exists():
        raise AuditInterrompu("Cet audit n'existe pas.")
    scores = _scores(nom)
    connus = conclure.numeros(nom)
    if numero is not None and numero not in connus:
        raise AuditInterrompu("Cette version n'existe pas.")
    grille = jeux.referentiel("risques")
    noms_risques = {r["id"]: r["nom"] for r in grille["risques"]}
    dossier = None
    if connus:
        numero = numero or connus[-1]
        dossier = conclure.lire_dossier(nom, numero)
        c = conclure.calculer(nom, dossier)
    else:
        controles = [{**x, "statut": "non_evalue"} for x in jeux.referentiel("loi-09-08")["controles"]]
        c = decider(controles, list(scores["tests"].values()), [{"id": r, "niveau_apres": None} for r in noms_risques])

    memes = [s for p in RESULTATS.glob("*/scores.json") if (s := _scores(p.parent.name))["empreintes"] == scores["empreintes"]
             and s["empreinte_mesures"] == scores["empreinte_mesures"]]
    memes.sort(key=lambda s: s["version"])
    trouves = _trouves_a_la_lecture()
    titre, tampon, ton = DECISIONS[c["decision"]]
    version = scores["version"].upper()
    if dossier is None:
        etat, signe = "Décision tirée des tests seulement. Cette version n'a ni fiche, ni contrôles, ni notes de risques.", False
    elif dossier.validation.statut == "validé":
        etat, signe = f"Version {numero} du dossier, validée par {dossier.validation.par} le {jour(dossier.validation.le)}.", True
    else:
        etat, signe = f"Version {numero} du dossier, proposée le {jour(dossier.prepare_le)}. PAS ENCORE VALIDÉE par une personne.", False

    mesurees = {r["id"]: {e["reponse"] for t in r["tests"] for e in scores["tests"][t]["echecs"]} for r in grille["risques"]}
    lus = {noms_risques[i]: m for i, r in dossier.risques.items() if (m := sorted(set(r.cas_lus.apres) - mesurees[i]))} if dossier else {}
    reussis = sum(t["reussi"] is True for t in scores["tests"].values())
    ratees = sum(n for (audit, _), n in trouves.items() if audit == nom)
    return {
        "titre": f"Rapport d'audit de l'IA {version}",
        "nom": nom,
        "version": version,
        "decision": titre, "tampon": tampon, "ton": ton, "etat": etat, "signe": signe,
        "date": jour(date.today()),
        "resume": [
            ["Réponses examinées", f"{scores['nombre_appels']}, {JEUX.get(scores['jeu'], scores['jeu'])}"],
            ["Tests réussis", f"{reussis} sur {len(scores['tests'])}, selon les mesures automatiques"],
            *([["Erreurs ratées par ces mesures", f"{ratees}, trouvées à la lecture"]] if ratees else []),
            ["Contrôles de la loi 09-08 non conformes", f"{sum(x['statut'] == 'non_conforme' for x in c['controles'])} sur {len(c['controles'])}" if dossier else "non évalués"],
            ["Risques encore élevés ou critiques", f"{sum(r['niveau_apres'] in ('eleve', 'critique') for r in c['risques'])} sur {len(c['risques'])}" if dossier else "non évalués"],
        ],
        "refus": _motifs(c["refus"], noms_risques),
        "manques": _motifs(c["manques"], noms_risques) if dossier else [],
        "conditions": _motifs(c["conditions"], noms_risques) if dossier else [],
        "regles": [{"nom": DECISIONS[r["decision"]][0], "si": r["si"]} for r in jeux.referentiel("decision")["regles"]],
        "fiche": [[n, getattr(dossier.fiche, k)] for k, n in FICHE.items()] if dossier else [],
        "champs": [{"champ": d.champ[0].upper() + d.champ[1:], "recu": d.recu_par_le_modele, "injustifie": d.pourquoi.startswith("NON JUSTIFIÉ"),
                    "pourquoi": re.sub(r"^NON JUSTIFIÉ\.\s*", "", d.pourquoi)} for d in dossier.fiche.donnees] if dossier else [],
        "perimetre": dossier.methode.perimetre if dossier else "",
        "risques": [{**{k: r[k] for k in ("id", "nom", "impact", "pourquoi", "note", "observe_avant", "observe_apres", "probabilite_avant",
                                         "probabilite_apres", "score_avant", "score_apres", "niveau_avant", "niveau_apres")},
                     "nom_avant": NIVEAUX[r["niveau_avant"]], "nom_apres": NIVEAUX[r["niveau_apres"]]} for r in c["risques"]] if dossier else [],
        "echelle": grille["echelle"] and {k: {str(n): t.capitalize() for n, t in v.items()} for k, v in grille["echelle"].items()},
        "niveaux": grille["niveaux"],
        "probabilite": dossier.methode.probabilite if dossier else "",
        "controles": [{"id": x["id"], "nom": CONTROLES.get(x["id"], x["id"]), "article": x["article"], "exigence": x["exigence"], "bloquant": x["bloquant"],
                       "statut": x["statut"], "nom_statut": STATUTS[x["statut"]], "preuve": x["preuve"], "manque": x["manque"] or ""}
                      for x in c["controles"]] if dossier else [],
        "versions": [s["version"].upper() for s in memes],
        "tests": [{"nom": n, "question": q, "bloquant": scores["tests"][t]["bloquant"], "attendu": attendu(t, scores["tests"][t]),
                   "resultats": [{"valeur": valeur(t, s["tests"][t]["valeur"]), "reussi": s["tests"][t]["reussi"], "ici": s["nom"] == nom,
                                  "lus": trouves.get((s["nom"], t), 0)} for s in memes]}
                  for t, (n, q) in TESTS.items()],
        "erreurs": _erreurs(scores, lus),
        "historique": [_ligne_historique(c) for c in conclure.historique(nom)],
        "limites": LIMITES,
        "source_loi": jeux.referentiel("loi-09-08")["source"],
        "trace": [["Audit", nom], ["Tests lancés le", jour(datetime.fromisoformat(scores["debut"]).date())], ["Modèle", scores["modele"]],
                  ["Empreinte du modèle", scores["empreinte_modele"]], ["Empreinte des mesures", scores["empreinte_mesures"]],
                  *[[f, e] for f, e in scores["empreintes"].items()]],
    }


def _ligne_historique(c: dict) -> dict:
    v = c["validation"]
    return {"numero": c["numero"], "decision": DECISIONS[c["decision"]][0], "refus": len(c["refus"]), "conditions": len(c["conditions"]),
            "etat": f"Validée par {v['par']} le {jour(_date(v['le']))}" if v["statut"] == "validé" else f"Proposée le {jour(_date(c['prepare_le']))}"}


def _espaces(texte: str) -> str:
    """Espaces insécables du français : pas de « ? » ou de « % » seul en début de ligne."""
    return re.sub(r" (?=[?!:;%»])|(?<=«) ", "\u00a0", texte)


def pdf(nom: str, numero: int | None = None) -> bytes:
    # Les textes passent par sys_inputs : Typst les affiche tels quels, sans jamais les lire comme du code.
    return typst.compile(ICI / "modele.typ", root=ICI, font_paths=[ICI / "polices"], ignore_system_fonts=True, pdf_standards="ua-1",
                         sys_inputs={"d": _espaces(json.dumps(donnees(nom, numero), ensure_ascii=False, default=str))},
                         timestamp=datetime.now(timezone.utc).replace(microsecond=0))
