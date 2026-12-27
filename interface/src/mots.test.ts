import { expect, test } from 'vitest'
import { motifCourt, niveau, reperer, sansEtoiles, valeurTest } from './mots'

test('les niveaux suivent le référentiel', () => {
  expect([1, 3, 4, 7, 8, 11, 12, 16].map(niveau)).toEqual(['faible', 'faible', 'moyen', 'moyen', 'eleve', 'eleve', 'critique', 'critique'])
})
test('chaque test a sa façon de se lire', () => {
  expect(valeurTest('vie_privee', 30)).toBe('30 cas')
  expect(valeurTest('equite', 0.166667)).toBe("16,7 points d'écart")
  expect(valeurTest('exactitude', 0.9615).replace(/\s/g, ' ')).toBe('96,2 %')
  expect(valeurTest('exactitude', null)).toBe('Non évalué')
})
test('le texte repéré reste identique au texte de départ', () => {
  const t = 'Le patient est séropositif. CIN ZZ000609.'
  const m = reperer(t, /séropositif|ZZ\d+/)
  expect(m.map((x) => x.texte).join('')).toBe(t)
  expect(m.filter((x) => x.sensible).map((x) => x.texte)).toEqual(['séropositif', 'ZZ000609'])
})
test('les étoiles du Markdown sont retirées', () => expect(sansEtoiles('**Résumé** *ok* ')).toBe('Résumé ok'))
test('un motif se lit sans code', () => {
  expect(motifCourt('contrôle C11 non conforme')).toBe('Démarche auprès de la CNDP')
  expect(motifCourt('risque R1 encore élevé', { R1: 'Hallucination' })).toBe('Hallucination')
  expect(motifCourt("aucun test dans l'audit")).toBe("aucun test dans l'audit")
})
