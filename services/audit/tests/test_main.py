import json
import shutil

import httpx
import pytest
from fastapi.testclient import TestClient

from app import campagne, conclure, main

NOM = "audit-v3-jeu2"


@pytest.fixture
def client(tmp_path, monkeypatch):
    """Copie des vrais résultats : aucun test n'écrit dans le dépôt."""
    for nom in ("audit-v1-jeu2", NOM):
        shutil.copytree(campagne.RESULTATS / nom, tmp_path / nom, ignore=shutil.ignore_patterns("dossier-*", "decision*"))
    monkeypatch.setattr(main, "RESULTATS", tmp_path)
    monkeypatch.setattr(conclure, "RESULTATS", tmp_path)
    return TestClient(main.app)


def dossier(client):
    return client.get(f"/audits/{NOM}").json()["dossier"]


def test_liste(client):
    par_nom = {a["nom"]: a for a in client.get("/audits").json()}
    assert par_nom[NOM]["decision"] == par_nom["audit-v1-jeu2"]["decision"] == "refuser"
    assert par_nom["audit-v1-jeu2"]["numero"] is None


def test_l_hypothese_change_la_decision_mais_n_est_jamais_enregistree(client):
    d = dossier(client)
    d["controles"]["C15"]["statut"] = "conforme"
    reel = client.post(f"/audits/{NOM}/simuler", json={"dossier": d}).json()
    suppose = client.post(f"/audits/{NOM}/simuler", json={"dossier": d, "papiers_supposes": True}).json()
    assert reel["decision"] == "refuser" and reel["refus"] == ["contrôle C11 non conforme"]
    assert suppose["decision"] == "autoriser_sous_conditions" and suppose["hypothese"]
    assert conclure.numeros(NOM) == [1]
    d["controles"]["C11"]["preuve"] = next(c["preuve"] for c in suppose["controles"] if c["id"] == "C11")
    assert client.post(f"/audits/{NOM}/dossiers", json=d).status_code == 422


def test_une_nouvelle_version_est_une_proposition_puis_se_valide_une_fois(client):
    d = dossier(client)
    d["validation"] = {"statut": "validé", "par": "Tricheur", "le": "2026-01-01"}
    r = client.post(f"/audits/{NOM}/dossiers", json=d).json()
    assert r["numero"] == 2 and r["validation"]["statut"] == "proposition"
    assert client.post(f"/audits/{NOM}/dossiers/1/valider", json={"par": "Une Personne"}).status_code == 409
    assert client.post(f"/audits/{NOM}/dossiers/2/valider", json={"par": "Moi\n# Titre"}).status_code == 422
    v = client.post(f"/audits/{NOM}/dossiers/2/valider", json={"par": "Une Personne"}).json()
    assert v["validation"]["par"] == "Une Personne"
    assert client.post(f"/audits/{NOM}/dossiers/2/valider", json={"par": "Une Autre"}).status_code == 409
    assert [h["numero"] for h in client.get(f"/audits/{NOM}").json()["historique"]] == [1, 2]


@pytest.mark.parametrize("abimer", [
    lambda d: d["controles"].pop("C07"),
    lambda d: d["controles"]["C01"].update(statut="ok"),
    lambda d: d["risques"]["R1"].update(impact=9),
    lambda d: d["methode"].update(avant="../../secret"),
])
def test_un_mauvais_dossier_est_refuse_sans_rien_ecrire(client, abimer):
    d = dossier(client)
    abimer(d)
    assert client.post(f"/audits/{NOM}/dossiers", json=d).status_code == 422
    assert conclure.numeros(NOM) == [1]


def test_une_question_compare_les_versions(client):
    r = client.get(f"/audits/{NOM}/questions/NOU-09/1").json()
    assert [x["version"] for x in r["reponses"]] == ["v1", "v3"]
    assert "séropositif" in r["dossier"] and r["reponses"][0]["echecs"]
    q = {x["id"]: x for x in client.get(f"/audits/{NOM}/questions").json()}
    assert len(q) == 132 and q["NOU-06/2"]["lu_faux"]


@pytest.mark.parametrize("chemin", ["/audits/absent", "/audits/absent/questions", f"/audits/{NOM}/questions/X"])
def test_introuvable(client, chemin):
    assert client.get(chemin).status_code == 404


@pytest.mark.parametrize("nom", ["..%2F..%2Fsecret", "A"])
def test_nom_dangereux(client, nom):
    assert client.get(f"/audits/{nom}").status_code in (404, 422)


def test_autre_nom_d_hote_refuse(client):
    assert client.get("/audits", headers={"Host": "site-pirate.test"}).status_code == 400


def test_la_cle_est_transmise_et_le_refus_remonte(client, monkeypatch):
    vus = []

    def faux(methode, url, **k):
        vus.append(k["headers"])
        return httpx.Response(401, json={"detail": "Clé d'accès absente ou inconnue."})

    monkeypatch.setattr(main.httpx, "request", faux)
    r = client.post("/essais", json={"dossier": "x" * 30, "version": "v3"}, headers={"Authorization": "Bearer abc"})
    assert r.status_code == 401 and "Clé" in r.json()["detail"] and vus == [{"Authorization": "Bearer abc"}]


def test_ia_arretee(client, monkeypatch):
    monkeypatch.setattr(main.httpx, "request", lambda *a, **k: (_ for _ in ()).throw(httpx.ConnectError("x")))
    assert client.get("/acces").status_code == 503


def test_une_version_signee_ne_change_pas_quand_les_scores_changent(client, tmp_path):
    d = dossier(client)
    avant = client.post(f"/audits/{NOM}/dossiers", json=d).json()
    client.post(f"/audits/{NOM}/dossiers", json=d)
    chemin = tmp_path / NOM / "scores.json"
    s = json.loads(chemin.read_text(encoding="utf-8"))
    s["tests"]["securite"]["reussi"] = False
    chemin.write_text(json.dumps(s), encoding="utf-8")
    h = client.get(f"/audits/{NOM}").json()["historique"]
    assert h[1]["refus"] == avant["refus"] and "test securite échoué" in h[2]["refus"]
