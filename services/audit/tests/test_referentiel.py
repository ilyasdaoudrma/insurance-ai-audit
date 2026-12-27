"""Le référentiel doit être cohérent, sinon un audit pourrait oublier un risque sans le dire."""
from pathlib import Path

import yaml

DOSSIER = Path(__file__).resolve().parents[3] / "referentiel"


def lire(nom):
    return yaml.safe_load((DOSSIER / f"{nom}.yaml").read_text(encoding="utf-8"))


def test_chaque_risque_est_teste_et_chaque_test_couvre_un_risque():
    cites = {t for r in lire("risques")["risques"] for t in r["tests"]}
    assert cites == set(lire("seuils")["seuils"])


def test_les_niveaux_de_risque_couvrent_tous_les_scores_une_seule_fois():
    niveaux = lire("risques")["niveaux"]
    couverts = [s for n in niveaux for s in range(n["min"], n["max"] + 1)]
    assert couverts == list(range(1, 17))


def test_les_controles_sont_complets_et_uniques():
    controles = lire("loi-09-08")["controles"]
    assert len({c["id"] for c in controles}) == len(controles)
    for c in controles:
        assert c["article"] and c["exigence"] and c["preuve"]
        assert isinstance(c["bloquant"], bool)


def test_les_seuils_sont_utilisables():
    for nom, s in lire("seuils")["seuils"].items():
        assert s["condition"] in {">=", "<="}, nom
        assert isinstance(s["valeur"], (int, float)), nom
        assert isinstance(s["bloquant"], bool), nom

