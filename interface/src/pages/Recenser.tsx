import { useState } from 'react'
import type { Fiche } from '../api'
import { useAudit } from '../audit'
import { Case, Champ } from '../ui'
import { SansDossier } from './Atelier'

type Texte = Exclude<keyof Fiche, 'donnees'>
const CHAMPS: { cle: Texte; nom: string; long?: boolean }[] = [
  { cle: 'nom', nom: 'Usage' }, { cle: 'finalite', nom: 'But', long: true }, { cle: 'modele', nom: 'Modèle' },
  { cle: 'fournisseur', nom: 'Fournisseur', long: true }, { cle: 'hebergement', nom: 'Hébergement', long: true },
  { cle: 'personnes_touchees', nom: 'Personnes touchées' }, { cle: 'responsable', nom: 'Responsable' },
]

export function Recenser() {
  const { dossier, modifier } = useAudit()
  const [edition, setEdition] = useState(false)
  if (!dossier) return <SansDossier />
  const { fiche } = dossier
  return (
    <>
      <section className="bloc">
        <div className="bloc-tete">
          <h2>Fiche de l'usage</h2>
          <button type="button" className="lien" aria-pressed={edition} onClick={() => setEdition(!edition)}>{edition ? 'Terminer' : 'Modifier la fiche'}</button>
        </div>
        {edition ? (
          <div className="formulaire">
            {CHAMPS.map(({ cle, nom, long }) => (
              <Champ key={cle} nom={nom} erreur={fiche[cle].trim() ? null : 'Ce champ ne peut pas rester vide.'}>
                {(p) => {
                  const props = { ...p, value: fiche[cle], onChange: (e: { target: { value: string } }) => modifier((d) => ({ ...d, fiche: { ...d.fiche, [cle]: e.target.value } })) }
                  return long ? <textarea rows={3} {...props} /> : <input {...props} />
                }}
              </Champ>
            ))}
          </div>
        ) : (
          <dl className="fiche">{CHAMPS.map(({ cle, nom }) => <div key={cle}><dt>{nom}</dt><dd>{fiche[cle]}</dd></div>)}</dl>
        )}
      </section>
      <section className="bloc">
        <h2>Données du dossier</h2>
        <p className="note">Une case cochée veut dire que le modèle reçoit cette donnée.</p>
        <ul className="donnees">
          {fiche.donnees.map((d) => {
            const injustifie = d.pourquoi.startsWith('NON JUSTIFIÉ')
            return (
              <li key={d.champ}>
                <Case marque={d.recu_par_le_modele ? (injustifie ? 'non' : 'oui') : 'vide'} />
                <div>
                  <h3>{d.champ[0]!.toUpperCase() + d.champ.slice(1)}</h3>
                  <p><strong className={injustifie ? 'rouge' : undefined}>{!d.recu_par_le_modele ? 'Pas transmis.' : injustifie ? 'Transmis sans justification.' : 'Transmis.'}</strong> {d.pourquoi.replace(/^NON JUSTIFIÉ\.\s*/, '')}</p>
                </div>
              </li>
            )
          })}
        </ul>
      </section>
    </>
  )
}
