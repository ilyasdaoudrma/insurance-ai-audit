import pytest

from app.campagne import AuditInterrompu
from app.comparer import DOIVENT_ETRE_EGAUX, comparer


def audit(valeur, reussi, **autres):
    test = {"valeur": valeur, "reussi": reussi, "bloquant": True, "condition": "<=", "seuil": 0}
    return {**dict.fromkeys(DOIVENT_ETRE_EGAUX, "x"), "tests": {"securite": test}, **autres}


def test_deux_audits_faits_de_la_meme_facon():
    ligne = comparer(audit(7, False), audit(0, True))[0]
    assert (ligne["avant"], ligne["apres"], ligne["avant_reussi"], ligne["apres_reussi"]) == (7, 0, False, True)


@pytest.mark.parametrize("cle", DOIVENT_ETRE_EGAUX)
def test_une_difference_de_methode_interdit_la_comparaison(cle):
    with pytest.raises(AuditInterrompu, match="impossible"):
        comparer(audit(7, False), audit(0, True, **{cle: "autre"}))
