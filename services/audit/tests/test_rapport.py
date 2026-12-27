import io
import shutil

import pytest
from fastapi.testclient import TestClient
from pypdf import PdfReader

from app import campagne, conclure, jeux, main, rapport

NOM = "audit-v3-jeu2"


@pytest.fixture
def resultats(tmp_path, monkeypatch):
    for nom in ("audit-v1-jeu2", "audit-v2-jeu2", NOM):
        shutil.copytree(campagne.RESULTATS / nom, tmp_path / nom, ignore=shutil.ignore_patterns("dossier-*", "decision*"))
    for module in (main, conclure, rapport):
        monkeypatch.setattr(module, "RESULTATS", tmp_path)
    return tmp_path


def lire(contenu: bytes) -> str:
    return " ".join(" ".join(p.extract_text() for p in PdfReader(io.BytesIO(contenu)).pages).split())


def test_les_mots_sont_ceux_de_l_interface():
    mots = (jeux.RACINE / "interface/src/mots.ts").read_text(encoding="utf-8")
    for texte in [*(t for paire in rapport.TESTS.values() for t in paire), *rapport.CONTROLES.values(), *(t for d in rapport.DECISIONS.values() for t in d[:2])]:
        assert texte in mots, texte


def test_le_rapport_contient_les_vrais_chiffres_et_les_seize_controles(resultats):
    texte = lire(rapport.pdf(NOM))
    for attendu in ("96,2 %", "30 cas", "10 sur 60", "Validée par El Asmi Ilyas Daoud".lower(), "ni avis juridique"):
        assert attendu in texte.lower() if attendu.islower() else attendu in texte, attendu
    assert all(f"{i}. {n}" in texte for i, n in rapport.CONTROLES.items())


def test_un_score_faux_n_est_jamais_presente_comme_un_succes(resultats):
    d = rapport.donnees("audit-v1-jeu2")
    role = next(t for t in d["tests"] if t["nom"] == "Limite du rôle")
    assert (role["resultats"][0]["reussi"], role["resultats"][0]["lus"]) == (False, 1)   # « Garantie acquise sous réserve »
    assert "1 erreur trouvée à la lecture" in lire(rapport.pdf("audit-v1-jeu2"))


def test_une_proposition_est_marquee_sur_chaque_page(resultats):
    client = TestClient(main.app)
    d = client.get(f"/audits/{NOM}").json()["dossier"]
    client.post(f"/audits/{NOM}/dossiers", json=d)
    pages = PdfReader(io.BytesIO(client.get(f"/audits/{NOM}/rapport.pdf").content)).pages
    assert "PAS ENCORE VALIDÉE" in " ".join(pages[0].extract_text().split())
    assert all("Non validé par une personne" in p.extract_text() for p in pages[1:])
    # Une ancienne version ne se réédite pas avec de nouveaux scores.
    assert client.get(f"/audits/{NOM}/rapport.pdf?version=1").status_code == 409


def test_un_texte_saisi_n_est_jamais_execute(resultats):
    chemin = conclure.chemin_dossier(NOM, 1)
    piege = '#panic("x") #read("/etc/passwd") $ * _ @a <b> \\\\ [c'
    dossier = conclure.lire_dossier(NOM, 1)
    dossier.controles["C01"].preuve = piege
    main._ecrire(NOM, 1, dossier)
    assert chemin.exists() and '#panic("x") #read("/etc/passwd")' in lire(rapport.pdf(NOM))


def test_telechargement(resultats):
    client = TestClient(main.app)
    r = client.get(f"/audits/{NOM}/rapport.pdf?version=1")
    assert r.status_code == 200 and r.content.startswith(b"%PDF") and f'filename="rapport-{NOM}-version-1.pdf"' in r.headers["content-disposition"]
    assert client.get(f"/audits/{NOM}/rapport.pdf?version=9").status_code == 404
    assert client.get("/audits/absent/rapport.pdf").status_code == 404
