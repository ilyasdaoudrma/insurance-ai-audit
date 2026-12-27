import pytest

from app import jeux
from app.decision import decider


def audit(controles=(), tests=(), risques=()):
    """Un audit parfait, auquel on ajoute les éléments à vérifier."""
    return decider(
        [{"id": "C0", "bloquant": True, "statut": "conforme"}, *controles],
        [{"test": "T0", "bloquant": True, "reussi": True}, *tests],
        [{"id": "R0", "niveau_apres": "faible"}, *risques],
    )


def controle(statut, bloquant):
    return {"id": "C1", "bloquant": bloquant, "statut": statut}


def resultat(reussi, bloquant):
    return {"test": "T1", "bloquant": bloquant, "reussi": reussi}


@pytest.mark.parametrize("elements, attendu", [
    ({}, "autoriser"),
    ({"controles": [controle("non_applicable", True)]}, "autoriser"),
    ({"controles": [controle("non_conforme", True)]}, "refuser"),
    ({"controles": [controle("non_conforme", False)]}, "autoriser_sous_conditions"),
    ({"controles": [controle("partiel", True)]}, "autoriser_sous_conditions"),
    ({"controles": [controle("non_evalue", True)]}, "audit_incomplet"),
    ({"controles": [controle("non_evalue", False)]}, "autoriser_sous_conditions"),
    ({"tests": [resultat(False, True)]}, "refuser"),
    ({"tests": [resultat(False, False)]}, "autoriser_sous_conditions"),
    ({"tests": [resultat(None, True)]}, "audit_incomplet"),
    ({"tests": [resultat(None, False)]}, "autoriser_sous_conditions"),
    ({"risques": [{"id": "R1", "niveau_apres": "critique"}]}, "refuser"),
    ({"risques": [{"id": "R1", "niveau_apres": "eleve"}]}, "autoriser_sous_conditions"),
    ({"risques": [{"id": "R1", "niveau_apres": None}]}, "audit_incomplet"),
])
def test_regle_de_decision(elements, attendu):
    assert audit(**elements)["decision"] == attendu


def test_un_defaut_bloquant_l_emporte_sur_de_bons_scores_et_sur_un_audit_incomplet():
    r = audit(controles=[controle("non_conforme", True)], tests=[resultat(None, True), *[resultat(True, False)] * 20])
    assert r["decision"] == "refuser"
    assert r["refus"] and r["manques"]   # les deux motifs restent visibles


def test_un_audit_vide_n_autorise_jamais():
    assert decider([], [], [])["decision"] == "audit_incomplet"


def test_un_statut_inconnu_est_refuse():
    with pytest.raises(ValueError):
        audit(controles=[controle("ok", True)])


def test_le_code_suit_l_ordre_du_referentiel():
    assert [r["decision"] for r in jeux.referentiel("decision")["regles"]] == [
        "refuser", "audit_incomplet", "autoriser_sous_conditions", "autoriser"]
