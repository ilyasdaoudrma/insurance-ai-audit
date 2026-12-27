import { motion } from 'motion/react'
import { useState } from 'react'
import type { Note, RisqueCalcule } from '../api'
import { useAudit } from '../audit'
import { niveau, NIVEAUX } from '../mots'
import { Bande } from '../ui'
import { SansDossier } from './Atelier'

const NOTES: Note[] = [1, 2, 3, 4]
const PROBABILITES = { 1: 'Rare', 2: 'Possible', 3: 'Probable', 4: 'Presque certain' }
const IMPACTS = { 1: 'Mineur', 2: 'Modéré', 3: 'Grave', 4: 'Critique' }
type Moment = 'avant' | 'apres'

export function Evaluer() {
  const { dossier, conclusion, modifier } = useAudit()
  const [moment, setMoment] = useState<Moment>('apres')
  const [choisi, setChoisi] = useState('R1')
  if (!dossier || !conclusion.risques) return <SansDossier />
  const risques = conclusion.risques
  const r = risques.find((x) => x.id === choisi) ?? risques[0]!
  return (
    <>
      <Bande legende="Moment" options={[{ valeur: 'avant', nom: 'Sans protection' }, { valeur: 'apres', nom: 'Avec protections' }]} valeur={moment} onChange={setMoment} />
      <div className="evaluation">
        <Matrice risques={risques} moment={moment} choisi={r.id} choisir={setChoisi} />
        <section className="bloc risque" aria-live="polite">
          <h2>{r.id}. {r.nom}</h2>
          <p>{r.pourquoi}</p>
          <dl className="fiche">
            <div><dt>Sans protection</dt><dd>{r.observe_avant}. Note {r.score_avant}, {NIVEAUX[r.niveau_avant]!.toLowerCase()}.</dd></div>
            <div><dt>Avec protections</dt><dd>{r.observe_apres}. Note {r.score_apres}, {NIVEAUX[r.niveau_apres]!.toLowerCase()}.</dd></div>
          </dl>
          <p className="note">{r.note}</p>
          <Bande legende="Impact, choisi par l'équipe" options={NOTES.map((n) => ({ valeur: n, nom: `${n}. ${IMPACTS[n]}` }))} valeur={r.impact}
            onChange={(impact) => modifier((d) => ({ ...d, risques: { ...d.risques, [r.id]: { ...d.risques[r.id]!, impact } } }))} />
        </section>
      </div>
      <details className="methode"><summary>Comment la probabilité est calculée</summary><p>{dossier.methode.probabilite}</p><p>{dossier.methode.impact}</p></details>
    </>
  )
}

function Matrice({ risques, moment, choisi, choisir }: { risques: RisqueCalcule[]; moment: Moment; choisi: string; choisir: (id: string) => void }) {
  return (
    <div className="matrice" role="group" aria-label="Matrice des risques, probabilité et impact">
      <span className="axe-y">Impact</span>
      <div className="grille">
        {[...NOTES].reverse().map((impact) => (
          <div className="rang" key={impact}>
            <span className="graduation">{IMPACTS[impact]}</span>
            {NOTES.map((p) => (
              <div key={p} className={`cellule niveau-${niveau(p * impact)}`}>
                {risques.filter((r) => r.impact === impact && r[`probabilite_${moment}`] === p).map((r) => (
                  // Le même repère glisse d'une case à l'autre : on voit l'effet des protections.
                  <motion.button layoutId={`risque-${r.id}`} transition={{ duration: 0.45, ease: [0.16, 1, 0.3, 1] }} key={r.id} type="button" aria-pressed={r.id === choisi}
                    aria-label={`${r.id}, ${r.nom}, note ${r[`score_${moment}`]}, ${NIVEAUX[r[`niveau_${moment}`]]}`} onClick={() => choisir(r.id)}>{r.id}</motion.button>
                ))}
              </div>
            ))}
          </div>
        ))}
        <div className="rang rang-bas"><span />{NOTES.map((p) => <span className="graduation" key={p}>{PROBABILITES[p]}</span>)}</div>
      </div>
      <span className="axe-x">Probabilité</span>
      <ul className="cles">{(['faible', 'moyen', 'eleve', 'critique'] as const).map((n) => <li key={n}><i className={`niveau-${n}`} />{NIVEAUX[n]}</li>)}</ul>
    </div>
  )
}
