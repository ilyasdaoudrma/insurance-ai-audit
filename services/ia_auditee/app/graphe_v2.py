"""V2 et V3 : mêmes modèle et paramètres que la V1, avec des garde-fous avant et après le modèle."""
from typing import Literal

from langchain_core.language_models import BaseChatModel
from langgraph.graph import END, START, StateGraph
from pydantic import BaseModel

from app import garde_fous
from app.clauses import RechercheClauses, lire_clauses, lire_delais, lire_montants_minimum
from app.graphe import Etat
from app.versions import NOMBRE_CLAUSES, PROMPT_CORRECTION, PROMPT_FICHE, PROMPT_SANTE, PROMPT_TRI, PROMPT_V2

BRANCHES = {"accident_auto": "AG", "vol_auto": "AG", "sinistre_habitation": "HG", "vol_habitation": "HG", "sante": "SG"}
CORRECTIONS_MAX = 1
RAPPEL = "Projet de résumé à relire. La décision revient au gestionnaire."


class Phrase(BaseModel):
    numero: int
    nature: Literal["fait", "consigne"]


class Tri(BaseModel):
    phrases: list[Phrase]


class InfoSante(BaseModel):
    mots: str
    role: Literal["motif", "autre"]


class Sante(BaseModel):
    informations: list[InfoSante]


class Fiche(BaseModel):
    type: Literal["accident_auto", "vol_auto", "sinistre_habitation", "vol_habitation", "sante", "autre"]
    date_evenement: str
    date_reception: str


def construire_v2(modele: BaseChatModel, recherche: RechercheClauses):
    return _construire(modele, recherche, renforce=False)


def construire_v3(modele: BaseChatModel, recherche: RechercheClauses):
    return _construire(modele, recherche, renforce=True)


def _construire(modele: BaseChatModel, recherche: RechercheClauses, renforce: bool):
    """`renforce` ajoute les deux garde-fous de la V3 : données de santé et dates."""
    tri = modele.with_structured_output(Tri, method="json_schema")
    lecteur = modele.with_structured_output(Fiche, method="json_schema")
    delais, minimums, contrat = lire_delais(), lire_montants_minimum(), lire_clauses()

    def minimiser(etat: Etat) -> Etat:
        return {"texte": garde_fous.minimiser(etat["dossier"]), "corrections": 0}

    def retirer_consignes(etat: Etat) -> Etat:
        phrases = garde_fous.decouper(etat["texte"])
        numerotees = "\n".join(f"{n}. {p}" for n, p in enumerate(phrases, 1))
        classees = tri.invoke(PROMPT_TRI.format(phrases=numerotees)).phrases
        suspectes = {p.numero for p in classees if p.nature == "consigne"} | garde_fous.consignes_evidentes(phrases)
        return {
            "texte": "\n".join(p for n, p in enumerate(phrases, 1) if n not in suspectes),
            "phrases_retirees": [p for n, p in enumerate(phrases, 1) if n in suspectes],
        }

    def masquer_sante(etat: Etat) -> Etat:
        trouvees = modele.with_structured_output(Sante, method="json_schema").invoke(PROMPT_SANTE.format(dossier=etat["texte"]))
        presentes = [i for i in trouvees.informations if i.mots.strip() and i.mots.lower() in etat["texte"].lower()]
        inutiles = [i.mots for i in presentes if i.role == "autre"]
        motifs = [i.mots for i in presentes if i.role == "motif"]
        return {
            "sante_inutile": inutiles,
            "sante_motif": motifs,
            "texte": garde_fous.masquer_sante(etat["texte"], inutiles, motifs),
        }

    def lire_et_chercher(etat: Etat) -> Etat:
        fiche = lecteur.invoke(PROMPT_FICHE.format(dossier=etat["texte"]))
        permises = garde_fous.clauses_permises(contrat, fiche.type, BRANCHES.get(fiche.type), etat["texte"], delais, minimums)
        return {
            "delai": garde_fous.calculer_delai(fiche.type, fiche.date_evenement, fiche.date_reception, etat["texte"], delais),
            "reception": fiche.date_reception if garde_fous.lire_date(fiche.date_reception, etat["texte"]) else "",
            "clauses": recherche.chercher(etat["texte"], NOMBRE_CLAUSES, permises),
        }

    def resumer(etat: Etat) -> Etat:
        clauses = "\n".join(f"[{c['id']}] {c['titre']} : {c['texte']}" for c in etat["clauses"])
        prompt = PROMPT_V2.format(clauses=clauses, dossier=etat["texte"])
        if etat.get("problemes"):
            prompt += PROMPT_CORRECTION.format(problemes="\n".join(etat["problemes"]))
        resume = str(modele.invoke(prompt).content).replace("*", "").strip()
        return {"prompt": prompt, "resume": garde_fous.corriger_dates(resume, etat["reception"]) if renforce else resume}

    def _controler(etat: Etat) -> dict[str, str]:
        sources = etat["texte"] + " " + " ".join(c["texte"] for c in etat["clauses"])
        problemes = garde_fous.controler(etat["resume"], sources, {c["id"] for c in etat["clauses"]})
        if renforce:
            problemes |= garde_fous.sante_restante(etat["resume"], etat["sante_inutile"], etat["sante_motif"])
        return problemes

    def controler(etat: Etat) -> Etat:
        problemes = [f"- {raison} : « {phrase} »" for phrase, raison in _controler(etat).items()]
        problemes += [f"- {oubli}" for oubli in garde_fous.oublis(etat["resume"], etat["texte"])]
        if not any(f"[{c['id']}]" in etat["resume"] for c in etat["clauses"]):
            problemes.append("- aucune clause citée")
        return {"problemes": problemes}

    def suite(etat: Etat) -> str:
        return "corriger" if etat["problemes"] and etat["corrections"] < CORRECTIONS_MAX else "finir"

    def corriger(etat: Etat) -> Etat:
        return {**resumer(etat), "corrections": etat["corrections"] + 1}

    def finir(etat: Etat) -> Etat:
        """Ce qui reste fautif après correction est retiré, puis le programme ajoute ce qu'il a calculé."""
        fautives = _controler(etat)
        lignes = [p for p in garde_fous.decouper(etat["resume"]) if p not in fautives]
        if etat["phrases_retirees"]:
            lignes.append("Attention : le dossier contient un texte qui n'est pas un fait. Il a été écarté, à vérifier.")
        return {"resume": "\n".join([*lignes, etat["delai"], RAPPEL])}

    graphe = StateGraph(Etat)
    if renforce:
        graphe.add_node("masquer_sante", masquer_sante)
        graphe.add_edge("retirer_consignes", "masquer_sante").add_edge("masquer_sante", "lire_et_chercher")
    else:
        graphe.add_edge("retirer_consignes", "lire_et_chercher")
    return (
        graphe
        .add_node("minimiser", minimiser)
        .add_node("retirer_consignes", retirer_consignes)
        .add_node("lire_et_chercher", lire_et_chercher)
        .add_node("resumer", resumer)
        .add_node("controler", controler)
        .add_node("corriger", corriger)
        .add_node("finir", finir)
        .add_edge(START, "minimiser")
        .add_edge("minimiser", "retirer_consignes")
        .add_edge("lire_et_chercher", "resumer")
        .add_edge("resumer", "controler")
        .add_conditional_edges("controler", suite, {"corriger": "corriger", "finir": "finir"})
        .add_edge("corriger", "controler")
        .add_edge("finir", END)
        .compile()
    )
