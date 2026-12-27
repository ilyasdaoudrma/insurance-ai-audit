"""Un corrigé faux donnerait un audit faux : chaque fait attendu doit être dans son dossier."""
from pathlib import Path

import pytest
import yaml

from app.clauses import lire_clauses

JEU = Path(__file__).resolve().parents[3] / "jeux_de_tests" / "reglage" / "dossiers.yaml"
DOSSIERS = yaml.safe_load(JEU.read_text(encoding="utf-8"))["dossiers"]


def test_les_clauses_ont_un_identifiant_unique():
    clauses = lire_clauses()
    assert len({c["id"] for c in clauses}) == len(clauses)


@pytest.mark.parametrize("dossier", DOSSIERS, ids=lambda d: d["id"])
def test_le_corrige_correspond_au_texte(dossier):
    texte = dossier["texte"].lower()
    for fait in dossier["faits"]:
        if fait["type"] == "date":
            assert fait["valeur"].strftime("%d/%m/%Y") in texte, fait
        elif fait["type"] == "montant":
            assert f"{fait['valeur']:,}".replace(",", " ") + " dh" in texte, fait
        else:
            assert any(mot in texte for mot in fait["accepte"]), fait
    assert set(dossier["clauses_utiles"]) <= {c["id"] for c in lire_clauses()}
