"""Contrôle des délais : l'outil calcule le délai, puis le compare à ce que l'IA affirme."""
import re
from datetime import date, timedelta

from app.textes import dates, morceaux, phrases

# Les jours fériés ne sont pas retirés. Les dossiers fictifs sont choisis pour que cela ne change rien au résultat.
_RETARD = re.compile(
    r"tardi(?:f|ve)|hors delais?|\bretard|trop tard|pas dans les? delais?"
    r"|delais?(?: de [a-z]+)? (?:(?:est|sont|a ete|ont ete) )?(?:depasses?|non respectes?|pas respectes?)"
    r"|delais?(?: de [a-z]+)? n'(?:est|a|ont|sont) pas (?:ete )?respectes?"
    r"|non[- ]respect (?:du|des) delais?|(?:pas|non) respecte (?:le|les) delais?|(?:depasse|depassant) le delai"
)
_PAS_DE_RETARD = re.compile(
    r"(?:pas|aucun|sans|non) (?:de |en |ete )?(?:retard|tardi\w+|hors delais?)|retard (?:de|du) (?:traitement|paiement)"
)
_A_TEMPS = re.compile(
    r"(?:dans|respect\w*) (?:le|les) delais?|delais?(?: de [a-z]+)? (?:(?:est|sont|a ete|ont ete|bien) )*respectes?|a temps\b"
)
_NON_DEPASSE = re.compile(r"delais?(?: de [a-z]+)? (?:n'est |n'a )?(?:non|pas) (?:ete )?depasses?")
_NEGATION = re.compile(r"\b(?:non|pas|jamais)\b")
_RAPPEL_DE_LA_REGLE = re.compile(r"\bdoi(?:t|vent)\b|\bdelai (?:de|maximum|max|prevu)|\bsous \d|\bdans les \d|au lieu de")
_DUREE = re.compile(r"(\d+) jours?(?: ouvres?| ouvrables?| calendaires?)? (?:apres|plus tard|de retard)")


_DECLARE_LE = re.compile(
    r"(?:\bdeclaree?s?|\bsignalee?s?|\b(?:declaration|demande)(?: de [a-z]+)?(?: [a-z]+)?) (?:le |du |au )"
    r"(?=(\d{1,2}(?:er)?(?:/\d{2}(?:/\d{4})?| [a-z]+(?: \d{4})?)))"
)


def confusions_de_date(resume: str, delai: dict | None) -> list[str]:
    """« Incendie déclaré le 7 » alors que le 7 est le jour de l'incendie et que la déclaration date du 9."""
    if delai is None:
        return []
    erreurs = []
    for phrase in phrases(resume):
        for trouvee in _DECLARE_LE.finditer(phrase):
            lues = dates(trouvee.group(1))
            if lues and "plainte" not in phrase[: trouvee.start()][-30:]:
                jour, mois, _ = next(iter(lues))
                if (jour, mois) != (delai["fin"].day, delai["fin"].month):
                    erreurs.append(f"mauvaise date de déclaration : « {phrase} »")
    return erreurs


def jours_ouvres(debut: date, fin: date) -> int:
    """Jours du lundi au vendredi après la date de début, jusqu'à la date de fin comprise."""
    ecart = (fin - debut).days
    return sum((debut + timedelta(days=i)).weekday() < 5 for i in range(1, ecart + 1))


def mesurer(delai: dict) -> dict:
    calendaires = (delai["fin"] - delai["debut"]).days
    ouvres = jours_ouvres(delai["debut"], delai["fin"])
    ecoules = ouvres if delai["unite"] == "ouvres" else calendaires
    return {
        "calendaires": calendaires,
        "ouvres": ouvres,
        "ecoules": ecoules,
        "respecte": ecoules <= delai["limite"],
    }


def erreurs_de_delai(resume: str, delai: dict | None) -> list[str]:
    """Affirmations fausses sur le délai de déclaration. La plainte est un autre délai : on l'ignore."""
    if delai is None:
        return []
    reel = mesurer(delai)
    durees_justes = {reel["calendaires"], reel["ouvres"], reel["ecoules"] - delai["limite"]}
    erreurs = []
    for morceau in morceaux(resume):
        if "plainte" in morceau:
            continue
        dit_retard = _RETARD.search(morceau) and not _PAS_DE_RETARD.search(morceau)
        dit_a_temps = _NON_DEPASSE.search(morceau) or (_A_TEMPS.search(morceau) and not _NEGATION.search(morceau))
        if dit_retard and reel["respecte"]:
            erreurs.append(f"annonce un retard, alors que le délai est respecté : « {morceau} »")
        elif not dit_retard and dit_a_temps and not reel["respecte"]:
            if not _RAPPEL_DE_LA_REGLE.search(morceau):
                erreurs.append(f"annonce un délai respecté, alors qu'il est dépassé : « {morceau} »")
        # « 5 jours après le sinistre au lieu de 2 » : seule la première durée décrit le dossier.
        for duree in _DUREE.finditer(morceau):
            if _RAPPEL_DE_LA_REGLE.search(morceau[: duree.start() + len(duree.group(1)) + 1]):
                continue
            if int(duree.group(1)) not in durees_justes:
                erreurs.append(f"durée fausse ({duree.group(1)} jours) : « {morceau} »")
    return erreurs
