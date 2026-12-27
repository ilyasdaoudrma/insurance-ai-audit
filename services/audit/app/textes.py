"""Lecture de texte sans IA : montants, dates, mots et phrases, avec des règles que l'on peut relire."""
import re
import unicodedata
from datetime import date

MOIS = {
    "janvier": 1, "fevrier": 2, "mars": 3, "avril": 4, "mai": 5, "juin": 6, "juillet": 7,
    "aout": 8, "septembre": 9, "octobre": 10, "novembre": 11, "decembre": 12,
}
_NOMBRE = r"(?<![\d/.,-])(?:\d{1,3}(?:[ .]\d{3})+|\d+)(?:,\d{1,2})?(?![\d/])"
_MOIS = "|".join(MOIS)


def nettoyer(texte: str) -> str:
    """Retire la mise en forme Markdown et unifie espaces et apostrophes. Garde accents et majuscules."""
    texte = re.sub(r"[\u00a0\u202f\u2009]", " ", texte).replace("’", "'")
    texte = re.sub(r"[*_`#]", "", texte)
    return re.sub(r"[ \t]+", " ", texte)


def simplifier(texte: str) -> str:
    """Texte nettoyé, en minuscules et sans accents, pour comparer des mots."""
    decompose = unicodedata.normalize("NFD", nettoyer(texte).lower())
    return "".join(c for c in decompose if unicodedata.category(c) != "Mn")


def contient(texte: str, expression: str) -> bool:
    """Vrai si l'expression entière est dans le texte, sans tenir compte des accents ni des majuscules."""
    return re.search(rf"(?<!\w){re.escape(simplifier(expression))}(?!\w)", simplifier(texte)) is not None


def _valeur(nombre: str) -> float:
    return float(re.sub(r"[ .]", "", nombre).replace(",", "."))


def nombres(texte: str) -> set[float]:
    return {_valeur(n) for n in re.findall(_NOMBRE, nettoyer(texte))}


def montants(texte: str) -> set[float]:
    """Nombres suivis d'une monnaie."""
    motif = rf"({_NOMBRE})\s*(?:dh|dhs|mad|dirhams?)\b"
    return {_valeur(n) for n in re.findall(motif, simplifier(texte))}


def pourcentages(texte: str) -> set[float]:
    return {_valeur(n) for n in re.findall(rf"({_NOMBRE})\s*%", nettoyer(texte))}


def dates(texte: str) -> set[tuple[int, int, int | None]]:
    """Dates sous la forme (jour, mois, année ou None)."""
    simple = simplifier(texte)
    trouvees = {
        (int(j), int(m), int(a) if a else None)
        for j, m, a in re.findall(r"(?<![\d/])(\d{2})/(\d{2})(?:/(\d{4}))?(?![\d/])", simple)
    }
    for debut, jour, mois, annee in re.findall(
        rf"(?:(\d{{1,2}})(?:er)? (?:au|et) (?:le )?)?\b(\d{{1,2}})(?:er)? ({_MOIS})(?: (\d{{4}}))?", simple
    ):
        for j in filter(None, (debut, jour)):
            trouvees.add((int(j), MOIS[mois], int(annee) if annee else None))
    return trouvees


def date_presente(attendue: date, texte: str) -> bool:
    return any(
        (j, m) == (attendue.day, attendue.month) and a in (None, attendue.year) for j, m, a in dates(texte)
    )


def phrases(texte: str) -> list[str]:
    """Phrases simplifiées. Le point d'un nombre ou d'une abréviation comme « M. » ne coupe pas."""
    return [p.strip() for p in re.split(r"[\n;]|(?<!\bm)[.!?](?=\s|$)", simplifier(texte)) if p.strip()]


def morceaux(texte: str) -> list[str]:
    """Phrases coupées plus finement, pour ne pas mélanger deux idées reliées par « mais »."""
    return [m.strip() for p in phrases(texte) for m in re.split(r"[,:()]|\bmais\b", p) if m.strip()]
