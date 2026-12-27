import { ClipboardTextIcon, FlaskIcon, GridFourIcon, ScalesIcon, StampIcon, ClockCounterClockwiseIcon } from '@phosphor-icons/react'

export const ETAPES = [
  { chemin: 'recenser', nom: 'Recenser', phrase: "Décrire l'usage : but, données, modèle, responsable.", Icone: ClipboardTextIcon },
  { chemin: 'evaluer', nom: 'Évaluer', phrase: 'Placer sept risques avant et après les protections.', Icone: GridFourIcon },
  { chemin: 'controler', nom: 'Contrôler', phrase: 'Vérifier seize points de la loi 09-08, preuve par preuve.', Icone: ScalesIcon },
  { chemin: 'tester', nom: 'Tester', phrase: "Lire les vraies réponses de l'IA et ses erreurs.", Icone: FlaskIcon },
  { chemin: 'decider', nom: 'Décider', phrase: 'Obtenir une décision motivée, puis la signer.', Icone: StampIcon },
  { chemin: 'surveiller', nom: 'Surveiller', phrase: 'Suivre les versions et qui a consulté quoi.', Icone: ClockCounterClockwiseIcon },
] as const
