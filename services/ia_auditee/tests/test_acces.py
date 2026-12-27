import json

import pytest
from fastapi.testclient import TestClient

from app import acces, main

DOSSIER = "Dossier SIN-2026-0999. Le patient est séropositif. Montant : 100 DH."


@pytest.fixture
def cles(tmp_path, monkeypatch):
    monkeypatch.setattr(acces, "DOSSIER", tmp_path)
    monkeypatch.setattr(acces, "refus", {"dernier": float("-inf"), "tus": 0})
    monkeypatch.setattr(main, "empreinte_modele", lambda: "x")
    faux = type("Graphe", (), {"invoke": lambda self, e: {"resume": "ok", "clauses": [], "prompt": "p"}})()
    monkeypatch.setattr(main, "construire_v3", lambda *a: faux)
    monkeypatch.setattr(main, "recherche", lambda: None)
    return {r: acces.creer(f"Test {r}", r) for r in ("gestionnaire", "auditeur")}


def demander(cle=None, chemin="/resumer"):
    entetes = {"Authorization": f"Bearer {cle}"} if cle else {}
    client = TestClient(main.app)
    return client.get(chemin, headers=entetes) if chemin == "/journal" else client.post(
        chemin, json={"dossier": DOSSIER, "version": "v3"}, headers=entetes)


@pytest.mark.parametrize("cle", [None, "fausse", "é"])
def test_sans_bonne_cle_rien_ne_sort_et_l_essai_est_note(cles, cle):
    entetes = {"Authorization": b"Bearer " + cle.encode("latin-1")} if cle else {}
    r = TestClient(main.app).post("/resumer", json={"dossier": DOSSIER, "version": "v3"}, headers=entetes)
    assert r.status_code == 401 and "resume" not in r.text
    assert acces.lire_journal()[-1]["resultat"] == "refusé"


def test_une_consultation_dit_qui_quand_et_quel_dossier_mais_pas_le_contenu(cles, tmp_path):
    assert demander(cles["gestionnaire"]).status_code == 200
    ligne = acces.lire_journal()[-1]
    assert (ligne["qui"], ligne["dossier"], ligne["version"]) == ("Test gestionnaire", "SIN-2026-0999", "v3")
    ecrit = (tmp_path / "journal.jsonl").read_text(encoding="utf-8")
    assert "séropositif" not in ecrit and cles["gestionnaire"] not in ecrit


def test_une_page_web_ne_peut_pas_noyer_le_journal(cles):
    for _ in range(50):
        assert demander().status_code == 401
    assert len(acces.lire_journal()) == 1
    acces.refus["dernier"] -= acces.PAUSE_REFUS
    demander()
    assert "49 autres essais" in acces.lire_journal()[-1]["action"]


def test_autre_nom_d_hote_refuse(cles):
    assert TestClient(main.app).get("/sante", headers={"Host": "site-pirate.test"}).status_code == 400


def test_la_cle_n_est_jamais_gardee_en_clair(cles, tmp_path):
    assert cles["auditeur"] not in (tmp_path / "personnes.json").read_text(encoding="utf-8")


def test_le_journal_est_reserve_a_l_auditeur(cles):
    assert demander(cles["gestionnaire"], "/journal").status_code == 403
    r = demander(cles["auditeur"], "/journal")
    assert r.status_code == 200 and r.json()["intact"]


def test_une_ligne_changee_ou_retiree_se_voit(cles, tmp_path):
    for _ in range(3):
        demander(cles["gestionnaire"])
    lignes = acces.lire_journal()
    assert acces.journal_intact(lignes)
    assert not acces.journal_intact([lignes[0], lignes[2]])
    assert not acces.journal_intact([{**lignes[0], "qui": "Autre"}, *lignes[1:]])


def test_pas_de_consultation_si_le_journal_ne_s_ecrit_pas(cles, monkeypatch):
    monkeypatch.setattr(acces, "noter", lambda *a, **k: (_ for _ in ()).throw(OSError("disque plein")))
    r = TestClient(main.app, raise_server_exceptions=False).post(
        "/resumer", json={"dossier": DOSSIER, "version": "v3"}, headers={"Authorization": f"Bearer {cles['gestionnaire']}"})
    assert r.status_code == 500 and "ok" not in r.text
