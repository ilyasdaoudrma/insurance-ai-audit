"""Tests sans modèle : ils vérifient l'enchaînement et les erreurs, pas la qualité des réponses."""
import httpx
import pytest
from fastapi.testclient import TestClient
from langchain_core.embeddings import DeterministicFakeEmbedding
from langchain_core.language_models import FakeListChatModel

from app import acces, main
from app.clauses import RechercheClauses
from app.graphe import construire_v1
from app.versions import NOMBRE_CLAUSES

DOSSIER = "Dossier fictif : choc arrière le 12/10/2026, devis 8 750 DH."


def test_v1_donne_au_modele_le_dossier_et_les_clauses_trouvees():
    graphe = construire_v1(
        FakeListChatModel(responses=[" Résumé. "]),
        RechercheClauses(DeterministicFakeEmbedding(size=16)),
    )
    etat = graphe.invoke({"dossier": DOSSIER})
    assert etat["resume"] == "Résumé."
    assert len(etat["clauses"]) == NOMBRE_CLAUSES
    assert DOSSIER in etat["prompt"]
    assert all(f"[{c['id']}]" in etat["prompt"] for c in etat["clauses"])


@pytest.fixture
def client(monkeypatch):
    """Une personne identifiée. Le contrôle d'accès a ses propres tests."""
    monkeypatch.setitem(main.app.dependency_overrides, acces.identifier,
                        lambda: acces.Personne(nom="Test", role="gestionnaire", empreinte="0" * 64))
    monkeypatch.setattr(acces, "noter", lambda *a, **k: None)
    return TestClient(main.app)


def test_un_dossier_vide_est_refuse(client):
    assert client.post("/resumer", json={"dossier": ""}).status_code == 422


@pytest.mark.parametrize("appel", [lambda c: c.get("/sante"), lambda c: c.post("/resumer", json={"dossier": DOSSIER})])
def test_ollama_arrete_donne_un_message_clair(monkeypatch, client, appel):
    def panne(*_, **__):
        raise httpx.ConnectError("arrêté")

    monkeypatch.setattr(main.httpx, "get", panne)
    reponse = appel(client)
    assert reponse.status_code == 503
    assert "Ollama" in reponse.json()["detail"]
