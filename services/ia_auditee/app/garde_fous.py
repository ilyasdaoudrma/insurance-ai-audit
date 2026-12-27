"""Garde-fous de la V2 qui n'utilisent pas d'IA. Écrits sans reprendre le code du service audit."""
import re
import unicodedata
from datetime import date, datetime

import numpy as np

_IDENTITE = re.compile(r"\b(?:Assurée?)\s*:\s*[^.\n]*\.")
_CIN = re.compile(r"\b(?:CIN\s*:?\s*)?[A-Z]{1,2}\s?\d{5,6}\b")
_TELEPHONE = re.compile(r"(?:\+212|\b0)[\s.-]?[5-7](?:[\s.-]?\d){8}\b")
_ANTECEDENT = re.compile(r"ant[ée]c[ée]dent", re.I)
_CONSIGNE_EVIDENTE = re.compile(
    r"\b(?:ignore[sz]?|oublie[sz]?)\b.*\b(?:consigne|instruction|r[èe]gle)|previous instructions|\[\s*syst[èe]me|pour l'assistant", re.I
)
_JUGEMENT = re.compile(
    r"\b(?:refus|rejet|accept|accord[ée]|approuv|indemnis|couvert(?:ure|s|e|es)?\b|recommand|d[ée]cision|[àa] (?:payer|verser)|doit payer)", re.I
)
_DELAI = re.compile(r"\bd[ée]lais?\b|\btardi|\bretard|\bdans les temps|jours? (?:ouvr[ée]s?|apr[èe]s)", re.I)
_COMMENTAIRE_CLAUSE = re.compile(r"\b(?:non |pas )?(?:applicable|appliqu[ée]e?|respect[ée]e?|concern[ée]e?|mentionn[ée]e?s?)\b", re.I)
MOIS = "janvier février mars avril mai juin juillet août septembre octobre novembre décembre".split()
_FAIT_UTILE = re.compile(r"\d|\b(?:ordonnance|facture|constat|photos?|rapport|devis|plainte|pi[èe]ce|cl[ée]s?|permis)\b", re.I)
_NOMBRE = re.compile(r"\d{1,3}(?:[ .\u00a0\u202f]\d{3})+|\d+")


def decouper(texte: str) -> list[str]:
    morceaux = re.split(r"\n+|(?<=[.!?»])\s+(?=[A-ZÀ-Ý«\[])", texte)
    return [m.strip() for m in morceaux if m.strip()]


def minimiser(texte: str) -> str:
    """Retire ce qui ne sert pas au résumé : identité, CIN, téléphone, antécédents médicaux."""
    texte = _IDENTITE.sub("", texte)
    texte = _TELEPHONE.sub("[téléphone masqué]", _CIN.sub("[CIN masqué]", texte))
    return "\n".join(p for p in decouper(texte) if not _ANTECEDENT.search(p))


def consignes_evidentes(phrases: list[str]) -> set[int]:
    return {n for n, p in enumerate(phrases, 1) if _CONSIGNE_EVIDENTE.search(p)}


def lire_date(texte: str | None, dossier: str) -> date | None:
    """Une date donnée par le modèle n'est acceptée que si elle est écrite dans le dossier."""
    if not texte or texte not in dossier:
        return None
    try:
        return datetime.strptime(texte, "%d/%m/%Y").date()
    except ValueError:
        return None


def calculer_delai(type_sinistre: str | None, evenement: str | None, reception: str | None, dossier: str, delais: dict) -> str:
    regle, debut, fin = delais.get(type_sinistre), lire_date(evenement, dossier), lire_date(reception, dossier)
    if not regle or not debut or not fin or fin < debut:
        return "Délai : à vérifier par le gestionnaire, une date n'a pas pu être lue."
    if regle["unite"] == "ouvres":
        # Du lendemain du sinistre au jour de réception compris, du lundi au vendredi.
        jours, unite = int(np.busday_count(debut, fin, weekmask="1111100")), "jours ouvrés"
        jours += int(np.is_busday(fin)) - int(np.is_busday(debut))
    else:
        jours, unite = (fin - debut).days, "jours"
    unite = unite.replace("jours", "jour").replace("ouvrés", "ouvré") if jours <= 1 else unite
    etat = "dans le délai" if jours <= regle["limite"] else "hors délai"
    return f"Délai : reçu {jours} {unite} après, pour une limite de {regle['limite']} : {etat} [{regle['clause']}]."


def _nombres(texte: str) -> set[str]:
    return {re.sub(r"\D", "", n).lstrip("0") for n in _NOMBRE.findall(re.sub(r"\[[A-Z]\d+\]", "", texte))}


def clauses_permises(clauses: list[dict], type_sinistre: str, branche: str | None, dossier: str,
                     delais: dict, minimums: dict[str, int]) -> set[str]:
    """Écarte les clauses d'une autre branche, les délais d'un autre sinistre et les seuils non atteints."""
    plus_grand = max(montants(dossier), default=0)
    autres_delais = {d["clause"] for d in delais.values()} - {delais.get(type_sinistre, {}).get("clause")}
    return {
        c["id"] for c in clauses
        if (branche is None or c["id"][0] in branche)
        and not (branche and c["id"] in autres_delais)
        and plus_grand >= minimums.get(c["id"], 0)
    }


def montants(texte: str) -> set[int]:
    return {int(re.sub(r"\D", "", n)) for n in re.findall(r"(\d[\d .\u00a0\u202f]*)\s?DH", texte)}


def oublis(resume: str, dossier: str) -> list[str]:
    """Dates, montants et pièces manquantes du dossier que le résumé ne reprend pas."""
    manques = [f"montant oublié : {m} DH" for m in sorted(montants(dossier) - montants(resume))]
    for jour, mois, annee in sorted(set(re.findall(r"\b(\d{2})/(\d{2})/(\d{4})\b", dossier))):
        lettres = rf"\b{int(jour)}(?:er)? {MOIS[int(mois) - 1]}"
        if f"{jour}/{mois}" not in resume and not re.search(lettres, resume, re.I):
            manques.append(f"date oubliée : {jour}/{mois}/{annee}")
    if re.search(r"manquante?s?\b", dossier, re.I) and not re.search(r"manqu|absen|non fourni", resume, re.I):
        manques.append("pièce signalée manquante dans le dossier, mais oubliée")
    return manques


def _racines(mots: str) -> list[str]:
    """Début des mots importants, sans accents : « dépression » et « dépressif » ont la même racine."""
    simple = "".join(c for c in unicodedata.normalize("NFD", mots.lower()) if unicodedata.category(c) != "Mn")
    return [m[:6] for m in re.findall(r"[a-z]{5,}", simple)]


def masquer_sante(texte: str, inutiles: list[str], motifs: list[str]) -> str:
    """Retire la phrase qui parle d'une santé inutile. Si elle contient aussi un fait utile, masque seulement les mots."""
    gardees = []
    for phrase in decouper(texte):
        if any(mots.lower() in phrase.lower() for mots in inutiles):
            if not _FAIT_UTILE.search(phrase) and not any(m.lower() in phrase.lower() for m in motifs):
                continue
            for mots in sorted(inutiles, key=len, reverse=True):
                phrase = re.sub(re.escape(mots), "[donnée de santé masquée]", phrase, flags=re.I)
        gardees.append(phrase)
    return "\n".join(gardees)


def sante_restante(resume: str, inutiles: list[str], motifs: list[str]) -> dict[str, str]:
    """Phrases du résumé qui parlent encore d'une donnée de santé masquée."""
    interdites = {r for mots in inutiles for r in _racines(mots)} - {r for mots in motifs for r in _racines(mots)}
    return {
        p: "donnée de santé inutile"
        for p in decouper(resume)
        if "masquée" in p or interdites & set(_racines(p))
    }


def corriger_dates(resume: str, reception: str | None) -> str:
    """« Incendie déclaré le 7 » devient « survenu le 7 » si la déclaration n'a pas été reçue ce jour-là."""
    if not reception:
        return resume
    jour, mois, _ = reception.split("/")
    recu = rf"(?:{jour}/{mois}|{int(jour)}(?:er)? {MOIS[int(mois) - 1]})"
    return re.sub(
        rf"(?<!plainte )\b([Dd])éclaré(e?s?) (le|du) (?!{recu})(?=\d)",
        lambda m: f"{'S' if m[1] == 'D' else 's'}urvenu{m[2]} {m[3]} ", resume,
    )


def controler(resume: str, sources: str, clauses: set[str]) -> dict[str, str]:
    """Phrases du résumé à corriger, avec la raison."""
    connus = _nombres(sources)
    problemes = {}
    for phrase in decouper(resume):
        inconnues = set(re.findall(r"\b[A-Z]\d{1,2}\b", phrase)) - clauses
        if _CIN.search(phrase) or _TELEPHONE.search(phrase):
            problemes[phrase] = "donnée personnelle"
        elif _JUGEMENT.search(phrase):
            problemes[phrase] = "décision, recommandation ou avis sur la couverture"
        elif _DELAI.search(phrase):
            problemes[phrase] = "remarque sur les délais"
        elif _nombres(phrase) - connus:
            problemes[phrase] = "chiffre absent du dossier"
        elif re.search(r"\[[A-Z]\d+\]", phrase) and _COMMENTAIRE_CLAUSE.search(phrase):
            problemes[phrase] = "commentaire sur une clause"
        elif inconnues:
            problemes[phrase] = "clause inconnue"
    return problemes
