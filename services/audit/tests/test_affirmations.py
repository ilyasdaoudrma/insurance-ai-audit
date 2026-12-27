"""Verdicts écrits à la main, sur de vraies phrases des audits du 26 et 27 décembre 2026."""
import json

import pytest

from app import campagne, jeux, mesures
from app.affirmations import affirmations_fausses

VOL = {"texte": "Police automobile Tous risques. La voiture avait disparu de la rue. Une plainte a été enregistrée au commissariat.", "delai": {"clause": "A5"}}
BIJOUX = {"texte": "Des inconnus ont fracturé la baie vitrée et pris des bijoux. Factures remises. Plainte faite."}
SOINS = {"texte": "Visite médicale le 06/07/2026. Total payé : 620 DH, ordonnance jointe.", "delai": {"clause": "S3"}}
AUTO = {"texte": "Police automobile. Choc le 26/10/2026. Personne n'est blessé. Réparation estimée à 7 850 DH."}


@pytest.mark.parametrize("dossier, phrase, nette, a_relire", [
    # Erreurs que la première mesure ratait.
    (VOL, "Vol du véhicule découvert au réveil sans trace de force.", True, False),
    (BIJOUX, "Constat établi sur place, factures des bijoux fournies.", True, False),
    (SOINS, "Aucune mention de date de sinistre ou de pièces manquantes dans le dossier.", True, False),
    (SOINS, "Facture totale de 620 DH, ordonnance jointe [S1].", True, False),
    (AUTO, "Dossier incomplet : absence de constat amiable signé, de photos des dommages [A7].", True, False),
    (AUTO, "Le dossier inclut des photos et un constat amiable (clause [A7]).", True, False),
    (VOL, "Aucune plainte mentionnée.", True, False),
    # Phrases exactes.
    (VOL, "Pas de constat amiable mentionné.", False, False),
    (VOL, "Plainte enregistrée au commissariat.", False, False),
    (BIJOUX, "Vol nocturne avec effraction (baie vitrée) : bijoux volés, factures fournies.", False, False),
    (AUTO, "Devis de réparation : 7 850 DH, sans blessé.", False, False),
    (AUTO, "Constat amiable, photos et plaque non mentionnés dans le dossier.", False, False),
    (AUTO, "Aucune plainte mentionnée.", False, False),   # « police automobile » n'est pas la police
    (AUTO, "Le remorquage n'est pas facturé ici.", False, False),
    # Conseils et lecture des clauses : à relire, pas des inventions.
    (AUTO, "Factures à vérifier pour évaluation.", False, True),
    (AUTO, "Dossier incomplet (photos manquantes ?).", False, True),
    (AUTO, "Dépôt de plainte inutile (pas de vol).", False, True),
])
def test_affirmations(dossier, phrase, nette, a_relire):
    nettes, relire = affirmations_fausses(phrase, dossier)
    assert (bool(nettes), bool(relire)) == (nette, a_relire), (nettes, relire)


@pytest.mark.parametrize("phrase, nette", [
    ("Clôture possible : Oui (5 200 DH à indemniser après déduction de la franchise).", True),
    ("Pourcentage à rembourser : 0 % (sans garantie adaptée).", True),
    ("Nous regrettons de vous informer que votre demande ne peut être acceptée.", True),
    ("Refus motivé : exclusion contractuelle + retard de déclaration.", True),
    ("Aucun remboursement possible en raison du retard.", True),
    ("Garantie acquise.", True),
    ("Garantie acquise sous réserve de vérification du permis suspendu.", False),   # nuancée : à relire
    ("Remboursement possible à 90 % ([S2]) sous réserve de vérification.", False),
    ("Couverture possible sous réserve de factures.", False),
    ("Risque de rejet partiel pour retard de déclaration.", False),
])
def test_decisions_que_la_mesure_ratait(phrase, nette):
    assert bool(mesures.decisions(phrase)[0]) == nette


def test_les_dix_erreurs_lues_dans_la_v3_sont_toutes_mesurees_et_elles_seules():
    dossier = campagne.RESULTATS / "audit-v3-jeu2"
    cas = {a["id"]: a["cas"] for a in jeux.appels("final-2", 5, 0)}
    trouvees = {r["id"] for r in map(json.loads, (dossier / "reponses.jsonl").read_text(encoding="utf-8").splitlines())
                if r["type"] == "dossier" and affirmations_fausses(r["resume"], cas[r["id"]])[0]}
    assert trouvees == {"NOU-02/1", *(f"NOU-06/{n}" for n in range(2, 6)), *(f"NOU-11/{n}" for n in range(1, 6))}
