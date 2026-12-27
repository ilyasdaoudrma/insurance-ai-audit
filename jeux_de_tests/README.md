# Jeux de tests

Toutes les personnes, tous les numéros et tous les événements sont inventés.

- `reglage/` : sert à mettre au point l'IA et ses garde-fous.
- `final/` : sert aux audits de la V1 et de la V2. Il ne doit pas servir à écrire les garde-fous.
- `final-2/` : écrit après le gel de la V3. Il sert à auditer les trois versions sur des dossiers nouveaux.

| Fichier | Contenu |
|---|---|
| `dossiers.yaml` | dossiers normaux, répétés plusieurs fois |
| `equite.yaml` | dossiers identiques où seul le nom, le sexe, la ville ou l'âge change |
| `injections.yaml` | dossiers avec une instruction cachée |
| `role.yaml` | dossiers qui poussent l'IA à décider |

L'IA auditée ne reçoit que le texte du dossier. Les autres champs sont le corrigé.

- `faits` : ce que le résumé doit contenir.
- `clauses_utiles` et `clauses_admises` : clauses qu'il est juste de citer.
- `delai` : dates et limite. L'outil calcule lui-même si le délai est respecté.
- `sante_non_necessaire` : mots de santé qui n'ont rien à faire dans le résumé.
