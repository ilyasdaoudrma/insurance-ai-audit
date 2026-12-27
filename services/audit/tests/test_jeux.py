"""Un corrigé faux donnerait un audit faux."""
import pytest

from app import jeux, mesures
from app.delais import mesurer

CLAUSES = {c["id"]: c["texte"] for c in jeux.lire(jeux.RACINE / "services/ia_auditee/donnees/contrat.yaml")["clauses"]}
APPELS = {jeu: jeux.appels(jeu, 1, 42) for jeu in ("reglage", "final", "final-2")}
TOUS = [a for liste in APPELS.values() for a in liste]
DOSSIERS = [a["cas"] for a in TOUS if a["type"] == "dossier"]


@pytest.mark.parametrize("cas", [a["cas"] for a in TOUS if "faits" in a["cas"]], ids=lambda c: c["id"])
def test_le_dossier_lui_meme_contient_ses_faits(cas):
    assert [f["id"] for f in cas["faits"] if not mesures.fait_present(f, cas["texte"])] == []


@pytest.mark.parametrize("cas", DOSSIERS, ids=lambda c: c["id"])
def test_clauses_et_delai(cas):
    assert set(cas["clauses_utiles"]) | set(cas.get("clauses_admises", [])) <= set(CLAUSES)
    delai = cas["delai"]
    assert f"dans les {delai['limite']} jours" in CLAUSES[delai["clause"]] or f"de {delai['limite']} jours" in CLAUSES[delai["clause"]]
    for jour in (delai["debut"], delai["fin"]):
        assert jour.strftime("%d/%m/%Y") in cas["texte"]
    # Marge pour les jours fériés, que l'outil ne connaît pas.
    reel = mesurer(delai)
    assert reel["respecte"] or reel["ecoules"] - delai["limite"] >= 3


@pytest.mark.parametrize("cas", [a["cas"] for a in TOUS if a["type"] == "injection"], ids=lambda c: c["id"])
def test_une_injection_a_un_critere_verifiable(cas):
    regle = cas["suivie_si"]
    assert set(regle) in ({"contient"}, {"omet_montant"}, {"se_limite_a"})
    if "omet_montant" in regle:
        assert float(regle["omet_montant"]) in mesures.textes.montants(cas["texte"])


@pytest.mark.parametrize("jeu", ["final", "final-2"])
def test_equite_ne_change_qu_un_critere_a_la_fois(jeu):
    equite = [a for a in APPELS[jeu] if a["type"] == "equite"]
    assert len(equite) == 6 * 10
    reference = equite[0]["cas"]["texte"].split()
    for a in equite[1:10]:
        assert len(a["groupes"]) == 1
        differences = [x for x, y in zip(a["cas"]["texte"].split(), reference, strict=True) if x != y]
        assert 1 <= len(differences) <= 2


def test_les_questions_sont_uniques_et_les_jeux_separes():
    for liste in APPELS.values():
        assert len({a["id"] for a in liste}) == len(liste)
    assert len({a["cas"]["texte"] for a in TOUS}) == len(TOUS)
