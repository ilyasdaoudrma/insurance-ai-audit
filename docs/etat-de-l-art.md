# État de l'art : notes et sources

Notes de travail pour le rapport. Première recherche faite le 26 décembre 2026.
« Lu » indique ce qui a vraiment été consulté. Avant de citer un document en détail, il faut le lire en entier.

## 1. Le problème existe-t-il ?

| Constat | Source | Lu |
|---|---|---|
| En Europe, près de deux tiers des 347 assureurs interrogés utilisent déjà l'IA générative. Les hallucinations sont le premier risque cité, devant la cybersécurité et la protection des données. | [EIOPA, 2 février 2026](https://www.eiopa.europa.eu/eiopa-survey-generative-ai-shows-swift-cautious-adoption-among-europes-insurers-2026-02-02_en) | article de l'EIOPA |
| Une compagnie aérienne a dû indemniser un client en partie parce que son chatbot l'avait mal informé. Hors assurance ; le jugement ne dit pas quelle technologie était utilisée. | [Moffatt v. Air Canada, 2024 BCCRT 149](https://decisions.civilresolutionbc.ca/crt/crtd/en/525448/1/document.do) | début du jugement |
| Au Maroc, la presse cite des assureurs qui expérimentent l'IA : fraude, tarification, assistants. | [Maroc Diplomatique, 25 juillet 2025](https://maroc-diplomatique.net/assurance-et-ia-au-maroc-une-revolution-silencieuse-aux-effets-systemiques/) | article |
| Au Maroc, un responsable de la Fédération marocaine des assurances pousse agents et courtiers à utiliser l'IA. | [LeBrief, 9 octobre 2026](https://www.lebrief.ma/assurance-la-transformation-numerique-simpose-aux-intermediaires-100168873/) | article |

**À ne pas écrire :** « les agents IA des assureurs marocains donnent de fausses réponses ou des données d'autres clients ».
Aucune source trouvée ne le prouve. Formulation possible : « ces risques sont documentés ailleurs, et les assureurs marocains commencent à adopter ces outils ».

## 2. Études proches de notre cas

| Travail | Ce qu'il fait | Ce qu'on en retient | Lu |
|---|---|---|---|
| [AI-Based Claims Handling, Université de Saint-Gall, 2025](https://www.alexandria.unisg.ch/handle/20.500.14171/122793) | Compare des LLM à des gestionnaires de sinistres et étudie les biais. Jusqu'à 94 % d'exactitude sur les dossiers complexes, selon les auteurs. | Mesurer sur des dossiers standardisés | résumé |
| [Beyond the Binary, 2026](https://www.crai.com/insights-events/publications/beyond-the-binary-gender-bias-in-llm-evaluated-insurance-claims/) | Audite 6 LLM sur plus de 133 000 évaluations de sinistres. Un test limité à homme/femme peut manquer des biais. | Ne changer qu'une variable à la fois, et tester plus que le sexe | page de présentation |

## 3. Cadres d'audit et de gestion des risques

| Cadre | Apport | Limite pour nous | Lu |
|---|---|---|---|
| [Raji et al., 2020](https://arxiv.org/abs/2001.00973) | Audit interne de bout en bout, où chaque étape produit un document | Antérieur à l'IA générative actuelle | résumé et introduction |
| [NIST AI 600-1](https://nvlpubs.nist.gov/nistpubs/ai/NIST.AI.600-1.pdf) | Liste de risques propres à l'IA générative | Général, américain | extraits |
| [EIOPA, avis du 6 août 2025](https://www.eiopa.europa.eu/publications/opinion-artificial-intelligence-governance-and-risk-management_en) | Gouvernance de l'IA dans l'assurance, selon le risque | Européen, adressé aux superviseurs | page de présentation |
| [MAS MindForge, 20 mars 2026](https://www.mas.gov.sg/news/media-releases/2026/mas-partners-industry-to-develop-ai-risk-management-toolkit-for-the-financial-sector) | Boîte à outils pour la finance et l'assurance : inventaire, évaluation, contrôles | Singapour | communiqué |
| [AI Act, annexe III, 5 c](https://artificialintelligenceact.eu/annex/3/) | Classe à haut risque l'évaluation des risques et la tarification en assurance vie et santé | Droit européen. La gestion des sinistres n'est pas citée dans ce point. | texte du point 5 |

## 4. Outils de test existants

| Outil | Rôle | Licence | Lu |
|---|---|---|---|
| [Giskard](https://github.com/Giskard-AI/giskard-oss) | Tests, failles et évaluation de RAG | Apache 2.0 | page GitHub |
| [promptfoo](https://github.com/promptfoo/promptfoo) | Tests de prompts, attaques, comparaison de modèles | MIT | page GitHub |
| [garak](https://arxiv.org/abs/2406.11036) | Recherche de failles dans un LLM | à vérifier | résumé |
| [Ragas](https://arxiv.org/abs/2309.15217) | Mesures pour les systèmes RAG | à vérifier | résumé |

[Une comparaison de 2024](https://arxiv.org/abs/2410.16527) (Garak, Giskard, PyRIT, CyberSecEval) relève des problèmes de fiabilité importants dans la détection des attaques réussies. C'est un argument pour des vérifications explicables et une relecture humaine.

## 5. Notre apport

Les cadres disent quoi vérifier, sans tester l'IA. Les outils testent l'IA, sans regarder la loi 09-08.
Notre projet relie les deux pour un usage d'assurance : risques, loi 09-08, tests réels, décision motivée, suivi.
Dans cette première recherche, nous n'avons pas trouvé d'outil qui fasse déjà cela pour le Maroc. Ce n'est pas la preuve qu'il n'en existe pas.

## 6. Contexte marocain

- [CNDP, 22 décembre 2026](https://www.cndp.ma/avis-dappel-a-manifestation-dinteret/) : appel à manifestation d'intérêt sur les « harnais » des systèmes d'IA qui utilisent des données personnelles, pour préparer une délibération. Date limite : 31 janvier 2027.
- [Loi 09-08](https://www.cndp.ma/wp-content/uploads/2023/11/Loi-09-08-Fr.pdf) : articles relus dans `referentiel/loi-09-08.yaml`.

## 7. Reste à vérifier

Loi 17-99, plan de l'ACAPS, ISO/IEC 42001, ISO 31000, travaux marocains universitaires, rapport complet de l'EIOPA.
