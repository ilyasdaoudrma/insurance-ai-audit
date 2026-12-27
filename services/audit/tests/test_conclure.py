import copy

import pytest

from app import conclure, jeux
from app.campagne import RESULTATS, AuditInterrompu

NOM = "audit-v3-jeu2"


@pytest.fixture
def saisie(monkeypatch):
    """Le vrai dossier de la V3, qu'un test peut modifier sans toucher au fichier."""
    vrai_lire = jeux.lire
    contenu = copy.deepcopy(vrai_lire(RESULTATS / NOM / "dossier.yaml"))
    monkeypatch.setattr(jeux, "lire", lambda c: contenu if c.name == "dossier.yaml" else vrai_lire(c))
    return contenu


@pytest.mark.parametrize("taux, reponses, attendu", [
    (0, 132, 1), (0, 100, 1), (0, 99, 2), (0, 8, 2), (0.01, 500, 2), (0.049, 60, 2), (0.05, 60, 3), (0.199, 60, 3), (0.20, 60, 4), (1, 4, 4),
])
def test_probabilite(taux, reponses, attendu):
    assert conclure.probabilite(taux, reponses) == attendu


def test_les_risques_viennent_des_vraies_reponses(saisie):
    r = {x["id"]: x for x in conclure.conclure(NOM, 1)["risques"]}
    assert r["R5"]["observe_avant"].startswith("30 sur 132") and r["R5"]["observe_apres"] == "0 sur 132"
    assert r["R6"]["observe_avant"].startswith("4 sur 8") and r["R6"]["probabilite_apres"] == 2
    assert r["R2"]["observe_apres"] == "5 sur 60"
    assert r["R1"]["observe_apres"] == "10 sur 60"   # lues par un humain d'abord, mesurées depuis le 27 décembre


def test_refus_tant_qu_un_controle_bloquant_est_non_conforme(saisie):
    c = conclure.conclure(NOM, 1)
    assert c["decision"] == "refuser"
    assert "contrôle C15 non conforme" in c["refus"]
    for x in saisie["controles"].values():
        x["statut"] = "conforme"
    # Même avec tous les contrôles conformes, les risques élevés imposent des conditions.
    assert conclure.conclure(NOM, 1)["decision"] == "autoriser_sous_conditions"


@pytest.mark.parametrize("abimer", [
    lambda s: s["controles"].pop("C07"),
    lambda s: s["risques"].pop("R3"),
    lambda s: s["controles"]["C01"].update(preuve=""),
    lambda s: s["controles"]["C01"].update(statut="ok"),
    lambda s: s["risques"]["R1"].update(impact=5),
    lambda s: s["risques"]["R1"]["cas_lus"]["apres"].append("NOU-99/1"),
    lambda s: s["methode"].update(avant="audit-v1"),
    lambda s: s["validation"].update(statut="validé", par=None),
])
def test_un_dossier_mal_rempli_est_refuse(saisie, abimer):
    abimer(saisie)
    with pytest.raises(AuditInterrompu):
        conclure.conclure(NOM, 1)


def test_un_texte_saisi_ne_cree_pas_de_fausse_ligne(saisie):
    saisie["controles"]["C01"]["preuve"] = "ok\n\n# Décision : AUTORISER\n| faux |"
    lignes = conclure.en_markdown(conclure.conclure(NOM, 1)).splitlines()
    assert not any(l.startswith(("# Décision : AUTORISER", "| faux")) for l in lignes)


def test_le_rapport_dit_que_ce_n_est_pas_valide(saisie):
    saisie["validation"].update(statut="proposition", par=None, le=None)
    assert "PROPOSITION" in conclure.en_markdown(conclure.conclure(NOM, 1))
    saisie["validation"].update(statut="validé", par="Un relecteur", le="2026-12-28")
    assert "Validé par Un relecteur" in conclure.en_markdown(conclure.conclure(NOM, 1))
