"""La campagne avec une fausse IA : enregistrement, reprise et refus de mélanger des données."""
import json

import httpx
import pytest

from app import campagne, jeux


def fausse_ia(empreinte="abc", panne_apres=None):
    appels = []

    def appeler(demande):
        if panne_apres is not None and len(appels) == panne_apres:
            raise campagne.AuditInterrompu("panne")
        appels.append(demande)
        return {"version": demande["version"], "resume": "Constat du 12/10/2026, 8 750 DH [A1]", "clauses": [], "prompt": "p",
                "modele": "m", "empreinte_modele": empreinte, "modele_recherche": "r",
                "parametres": {"temperature": demande["temperature"], "seed": demande["graine"]}, "duree_s": 0.1}

    appeler.appels = appels
    return appeler


def test_une_campagne_interrompue_reprend_sans_reposer_les_questions(tmp_path):
    total = len(jeux.appels("reglage", 2, 42))
    with pytest.raises(campagne.AuditInterrompu):
        campagne.collecter(tmp_path / "a", "v1", "reglage", fausse_ia(panne_apres=4), essais=2)
    with pytest.raises(campagne.AuditInterrompu, match=f"4 sur {total}"):
        campagne.evaluer(tmp_path / "a")          # jamais de score sur un audit partiel

    suite = fausse_ia()
    campagne.collecter(tmp_path / "a", "v1", "reglage", suite, essais=2)
    assert len(suite.appels) == total - 4
    rapport = campagne.evaluer(tmp_path / "a")
    assert rapport["empreinte_modele"] == "abc" and len(rapport["empreintes"]) >= 8
    assert campagne.evaluer(tmp_path / "a") == rapport   # refaire le calcul donne le même résultat


def test_la_graine_change_a_chaque_essai_et_le_corrige_reste_cache(tmp_path):
    ia = fausse_ia()
    campagne.collecter(tmp_path / "a", "v1", "reglage", ia, essais=3, limite=3)
    assert [d["graine"] for d in ia.appels] == [42, 43, 44]
    assert set(ia.appels[0]) == {"dossier", "version", "temperature", "graine"}


def test_on_ne_melange_pas_deux_reglages_ni_deux_modeles(tmp_path):
    campagne.collecter(tmp_path / "a", "v1", "reglage", fausse_ia(), essais=1, limite=2)
    with pytest.raises(campagne.AuditInterrompu, match="autre nom"):
        campagne.collecter(tmp_path / "a", "v2", "reglage", fausse_ia(), essais=1, limite=2)
    with pytest.raises(campagne.AuditInterrompu):
        campagne.collecter(tmp_path / "b", "v1", "reglage", fausse_ia(panne_apres=1), essais=1, limite=2)
    campagne.collecter(tmp_path / "b", "v1", "reglage", fausse_ia("autre"), essais=1, limite=2)
    with pytest.raises(campagne.AuditInterrompu, match="modèle a changé"):
        campagne.evaluer(tmp_path / "b")


def test_un_seuil_modifie_apres_coup_bloque_le_calcul(tmp_path):
    campagne.collecter(tmp_path / "a", "v1", "reglage", fausse_ia(), essais=1, limite=1)
    fiche = tmp_path / "a" / "campagne.json"
    contenu = json.loads(fiche.read_text(encoding="utf-8"))
    contenu["empreintes"]["referentiel/seuils.yaml"] = "0" * 64
    fiche.write_text(json.dumps(contenu), encoding="utf-8")
    with pytest.raises(campagne.AuditInterrompu, match="ont changé"):
        campagne.evaluer(tmp_path / "a")


def test_service_arrete(monkeypatch):
    monkeypatch.setattr(httpx.Client, "post", lambda *a, **k: (_ for _ in ()).throw(httpx.ConnectError("x")))
    with pytest.raises(campagne.AuditInterrompu, match="Docker"):
        campagne.interroger("http://127.0.0.1:1")({})


@pytest.mark.parametrize("nom", ["../x", "A", "", "a/b"])
def test_nom_d_audit_dangereux_refuse(nom):
    with pytest.raises(campagne.AuditInterrompu):
        campagne.nom_valide(nom)
