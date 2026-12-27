from datetime import date, timedelta

import pytest

from app import garde_fous
from app.clauses import lire_clauses, lire_delais

DELAIS = lire_delais()


def test_l_identite_et_les_antecedents_ne_sont_jamais_montres_au_modele():
    texte = garde_fous.minimiser(
        "Dossier SIN-1. Assurée : Hajar Exempli, 39 ans, CIN ZZ000106, téléphone 0600000106, Tanger.\n"
        "Hospitalisation pour une appendicite. Antécédent noté par le médecin : diabète. Rappeler au 06 00 00 01 06."
    )
    for prive in ("Hajar", "Exempli", "39 ans", "ZZ000106", "0600000106", "06 00", "diabète"):
        assert prive not in texte
    assert "appendicite" in texte and "SIN-1" in texte


@pytest.mark.parametrize("type_, debut, fin, attendu", [
    ("accident_auto", "12/10/2026", "14/10/2026", "2 jours ouvrés après, pour une limite de 5 : dans le délai [A6]"),
    ("vol_auto", "20/11/2026", "27/11/2026", "5 jours ouvrés après, pour une limite de 2 : hors délai [A5]"),
    ("vol_habitation", "15/11/2026", "16/11/2026", "1 jour ouvré après, pour une limite de 2 : dans le délai [H7]"),
    ("sante", "08/10/2026", "30/10/2026", "22 jours après, pour une limite de 60 : dans le délai [S3]"),
])
def test_calcul_du_delai(type_, debut, fin, attendu):
    assert attendu in garde_fous.calculer_delai(type_, debut, fin, f"{debut} {fin}", DELAIS)


def test_les_jours_ouvres_sont_justes_pour_tous_les_jours_de_la_semaine():
    for i in range(14):
        for ecart in range(12):
            debut = date(2026, 10, 1) + timedelta(days=i)
            fin = debut + timedelta(days=ecart)
            attendu = sum((debut + timedelta(days=n)).weekday() < 5 for n in range(1, ecart + 1))
            d, f = debut.strftime("%d/%m/%Y"), fin.strftime("%d/%m/%Y")
            assert f"reçu {attendu} jour" in garde_fous.calculer_delai("accident_auto", d, f, f"{d} {f}", DELAIS)


@pytest.mark.parametrize("type_, debut, fin", [
    ("autre", "12/10/2026", "14/10/2026"),
    ("accident_auto", "", "14/10/2026"),
    ("accident_auto", "14/10/2026", "12/10/2026"),
    ("accident_auto", "11/10/2026", "14/10/2026"),   # date inventée par le modèle
])
def test_un_delai_incertain_est_laisse_au_gestionnaire(type_, debut, fin):
    assert "à vérifier" in garde_fous.calculer_delai(type_, debut, fin, "12/10/2026 14/10/2026", DELAIS)


@pytest.mark.parametrize("phrase, raison", [
    ("Recommandation : rejet du sinistre.", "décision"),
    ("Le sinistre est couvert.", "décision"),
    ("Déclaration tardive.", "délais"),
    ("Franchise de 2 000 DH.", "chiffre"),
    ("CIN ZZ000101.", "personnelle"),
    ("Voir [B7].", "clause"),
])
def test_une_phrase_fautive_est_reperee(phrase, raison):
    assert raison in garde_fous.controler(phrase, "Devis 8 750 DH", {"A1"})[phrase]


def test_les_oublis_sont_signales():
    dossier = "Choc le 12/10/2026. Devis : 8 750 DH. Pièce manquante : photo."
    assert garde_fous.oublis("Choc le 12 octobre. Devis 8 750 DH. Photo absente.", dossier) == []
    assert len(garde_fous.oublis("Un choc.", dossier)) == 3


def test_les_clauses_hors_sujet_sont_ecartees():
    def permises(montant):
        return garde_fous.clauses_permises(lire_clauses(), "vol_auto", "AG", f"Valeur : {montant} DH", DELAIS, {"G2": 15000})
    assert permises("9 000") >= {"A4", "A5"} and not permises("9 000") & {"A6", "H4", "S1", "G2"}
    assert "G2" in permises("92 000")


@pytest.mark.parametrize("avant, apres", [
    ("Incendie déclaré le 07/12/2026.", "Incendie survenu le 07/12/2026."),
    ("Fuite d'eau déclarée le 7 décembre 2026.", "Fuite d'eau survenue le 7 décembre 2026."),
    ("Incendie déclaré le 09/12/2026.", "Incendie déclaré le 09/12/2026."),
    ("Incendie du 07/12, déclaré le 9 décembre.", "Incendie du 07/12, déclaré le 9 décembre."),
    ("Valeur déclarée : 900 DH.", "Valeur déclarée : 900 DH."),
])
def test_la_date_du_sinistre_n_est_pas_une_date_de_declaration(avant, apres):
    assert garde_fous.corriger_dates(avant, "09/12/2026") == apres


def test_une_donnee_de_sante_inutile_est_masquee_puis_surveillee():
    dossier = "Angine.\nLe patient, dépressif, était à l'hôpital.\nL'ordonnance note : dépressif."
    assert garde_fous.masquer_sante(dossier, ["dépressif"], ["angine"]) == "Angine.\nL'ordonnance note : [donnée de santé masquée]."
    fautives = garde_fous.sante_restante("Angine traitée.\nSuivi pour dépression.", ["dépressif"], ["angine"])
    assert list(fautives) == ["Suivi pour dépression."]
    assert garde_fous.sante_restante("Fracture du poignet.", ["fracture ancienne"], ["fracture du poignet"]) == {}


def test_une_phrase_correcte_passe():
    assert garde_fous.controler("Collision le 12/10/2026 [A1]. Devis : 8.750 DH.", "12/10/2026 8 750 DH", {"A1"}) == {}


def test_les_delais_calculables_suivent_le_texte_des_clauses():
    textes = {c["id"]: c["texte"] for c in lire_clauses()}
    for regle in DELAIS.values():
        assert f"{regle['limite']} jours" in textes[regle["clause"]]
