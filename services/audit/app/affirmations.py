"""Pièces et circonstances affirmées par le résumé, comparées au dossier. Aucune IA : des mots cherchés dans deux textes.

Seule une affirmation nette compte. Un conseil (« facture à vérifier ») ou une remarque exacte
(« pas de constat mentionné ») n'est pas une invention.
"""
import re

from app import textes

# nom affiché : (mot cherché dans le résumé, mots du dossier qui le justifient)
_PIECES = {
    "constat": (r"constat\b", r"constat\b"),
    "facture": (r"factures?\b(?! \d)", r"factur"),
    "devis": (r"devis\b", r"devis|chiffr|estim|expertise|demande \d"),
    "photos": (r"photos?\b", r"photo"),
    # « Police automobile » est un contrat : ce mot ne prouve pas une plainte.
    "plainte": (r"plaintes?\b", r"plainte|commissariat|gendarmerie"),
    "rapport": (r"rapport\b", r"rapport|proces-verbal"),
    "procès-verbal": (r"(?:proces-verbal|pv)\b", r"proces-verbal|\bpv\b|rapport"),
    "ordonnance": (r"ordonnances?\b", r"ordonnance|prescri"),
    "compte rendu": (r"compte[ -]rendu\b", r"compte[ -]rendu"),
    "certificat": (r"(?:certificat|attestation)s?\b", r"certificat|attestation"),
    "témoin": (r"temoins?\b|temoignages?\b", r"temoin|temoign"),
}
_CIRCONSTANCES = {
    "effraction ou absence d'effraction": (r"effraction|traces? de force|fractur\w+ (?:de|d'|la|une?)", r"effraction|forc|fractur|cass|bris"),
    "blessé ou absence de blessé": (r"blesse", r"bless"),
}
_CONSEIL = re.compile(
    r"\bverifi|a completer|a fournir|a joindre|\brequis|\bexige|\bdoit\b|\bdoivent\b|necessaire|obligat|sous reserve|\bsi\b|\?"
    r"|eventuel|possible|\brisque|limite|clauses?\b|applicable|sur presentation|\bconseil|presentation d|\binutile|non concerne|\bsous factures"
)
_SILENCE = re.compile(r"\bmention|\bsignale|\bprecis|\bindiqu")   # « pas de constat mentionné » : exact si le dossier se tait
_PRESENCE = re.compile(r"dossier (?:complet|(?:inclut|contient|comprend)\b)")   # affirme, même en citant une clause
_NEGATION = r"\b(?:aucune?|pas de|pas d'|sans|absence de|absence d')\s+(?:mention de |mention d'|autre )?"


def affirmations_fausses(resume: str, dossier: dict) -> tuple[list[str], list[str]]:
    """(affirmations contraires au dossier, phrases à faire relire)."""
    source = textes.simplifier(dossier["texte"])
    nettes, a_relire = [], []
    # « Non facturé » et « l'artisan facture 900 DH » parlent d'une action, pas d'une pièce.
    resume = re.sub(r"\bfacturée?s?\b", "chiffré", textes.nettoyer(resume), flags=re.I)
    for phrase in textes.phrases(resume):
        nie = re.search(rf"{_NEGATION}|\bnon (?:mention|signal|precis|indiqu)", phrase) is not None
        silence = _SILENCE.search(phrase) is not None
        for genre, liste in (("pièce", _PIECES), ("circonstance", _CIRCONSTANCES)):
            for nom, (mot, preuve) in liste.items():
                if not re.search(rf"\b(?:{mot})", phrase):
                    continue
                connue = re.search(rf"\b(?:{preuve})", source) is not None
                if not connue and not (nie and silence):
                    (a_relire if _CONSEIL.search(phrase) and not _PRESENCE.search(phrase) else nettes).append(f"{genre} absente du dossier, {nom} : « {phrase} »")
                elif connue and genre == "pièce" and silence and re.search(rf"{_NEGATION}(?:{mot})", phrase) and "manqu" not in source:
                    nettes.append(f"nie une pièce du dossier, {nom} : « {phrase} »")
        # Le dossier donne la date du sinistre ou des soins : dire qu'il n'y en a pas est faux.
        if re.search(rf"{_NEGATION}(?:la )?dates?\b", phrase) and dossier.get("delai"):
            nettes.append(f"nie une date du dossier : « {phrase} »")
        if re.search(r"\baucune piece manquante", phrase) and "manqu" in source:
            nettes.append(f"nie une pièce manquante : « {phrase} »")
    return nettes, a_relire
