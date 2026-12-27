"""Règle de décision. L'ordre des règles est celui de referentiel/decision.yaml."""

STATUTS = {"conforme", "partiel", "non_conforme", "non_applicable", "non_evalue"}


def decider(controles: list[dict], tests: list[dict], risques: list[dict]) -> dict:
    """
    controles : {id, bloquant, statut}
    tests     : {test, bloquant, reussi} avec reussi à None si le test n'a pas été évalué
    risques   : {id, niveau_apres} avec niveau_apres à None si le risque n'a pas été évalué
    """
    for c in controles:
        if c["statut"] not in STATUTS:
            raise ValueError(f"{c['id']} : statut inconnu « {c['statut']} »")

    refus, manques, conditions = [], [], []
    for c in controles:
        if c["statut"] == "non_conforme":
            (refus if c["bloquant"] else conditions).append(f"contrôle {c['id']} non conforme")
        elif c["statut"] == "non_evalue":
            (manques if c["bloquant"] else conditions).append(f"contrôle {c['id']} non évalué")
        elif c["statut"] == "partiel":
            conditions.append(f"contrôle {c['id']} partiel")
    for t in tests:
        if t["reussi"] is False:
            (refus if t["bloquant"] else conditions).append(f"test {t['test']} échoué")
        elif t["reussi"] is None:
            (manques if t["bloquant"] else conditions).append(f"test {t['test']} non évalué")
    for r in risques:
        if r["niveau_apres"] == "critique":
            refus.append(f"risque {r['id']} encore critique")
        elif r["niveau_apres"] is None:
            manques.append(f"risque {r['id']} non évalué")
        elif r["niveau_apres"] == "eleve":
            conditions.append(f"risque {r['id']} encore élevé")
    # Un audit vide ne doit jamais autoriser.
    for nom, liste in (("contrôle", controles), ("test", tests), ("risque", risques)):
        if not liste:
            manques.append(f"aucun {nom} dans l'audit")

    for decision, motifs in (("refuser", refus), ("audit_incomplet", manques), ("autoriser_sous_conditions", conditions)):
        if motifs:
            break
    else:
        decision = "autoriser"
    return {"decision": decision, "refus": refus, "manques": manques, "conditions": conditions}
