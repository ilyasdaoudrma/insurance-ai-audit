import { motion } from 'motion/react'
import { useEffect, useId, useState, type ReactNode } from 'react'
import { ErreurApi } from './api'
import { DECISIONS } from './mots'
import type { Decision, Statut } from './api'

export type Marque = 'oui' | 'non' | 'partiel' | 'vide' | 'sans'
export const marqueStatut: Record<Statut, Marque> = {
  conforme: 'oui', partiel: 'partiel', non_conforme: 'non', non_applicable: 'sans', non_evalue: 'vide',
}
export const marqueTest = (reussi: boolean | null): Marque => (reussi === null ? 'vide' : reussi ? 'oui' : 'non')

const TRAITS: Record<Marque, string[]> = {
  oui: ['M5 13.5 10 19 20.5 4.5'], non: ['M5 5.5 19.5 19', 'M19 4.5 5.5 19.5'], partiel: ['M5 19 19.5 5'], sans: ['M6 12.5h12.5'], vide: [],
}

/** La case du constat, cochée au stylo. Décorative : le texte à côté dit toujours la même chose. */
export function Case({ marque }: { marque: Marque }) {
  return (
    <svg className={`case case-${marque}`} viewBox="0 0 24 24" aria-hidden="true">
      <rect x="1.25" y="1.25" width="21.5" height="21.5" />
      {TRAITS[marque].map((d) => <path key={d} d={d} pathLength={1} />)}
    </svg>
  )
}

export function Tampon({ decision, hypothese, version }: { decision: Decision; hypothese?: boolean; version?: string }) {
  const d = DECISIONS[decision]
  return (
    <div className={`tampon ton-${d.ton}${hypothese ? ' tampon-suppose' : ''}`}>
      <strong>{d.tampon}</strong>
      <span>{hypothese ? 'par hypothèse' : version ?? 'décision de l’audit'}</span>
    </div>
  )
}

/** Choix parmi 2 à 5 options : une bande jointe, avec de vrais boutons radio et un repère qui glisse. */
export function Bande<T extends string | number>({ legende, options, valeur, onChange, cachee = false }: {
  legende: string; options: { valeur: T; nom: string }[]; valeur: T; onChange: (v: T) => void; cachee?: boolean
}) {
  const id = useId()
  return (
    <fieldset className="bande">
      <legend className={cachee ? 'lecteur' : undefined}>{legende}</legend>
      <div>
        {options.map((o) => (
          <label key={o.valeur}>
            <input type="radio" name={id} checked={o.valeur === valeur} onChange={() => onChange(o.valeur)} />
            {o.valeur === valeur && <motion.i layoutId={id} transition={{ duration: 0.22, ease: 'easeOut' }} />}
            <span>{o.nom}</span>
          </label>
        ))}
      </div>
    </fieldset>
  )
}

export function Champ({ nom, aide, erreur, children }: { nom: string; aide?: string; erreur?: string | null; children: (props: { id: string; 'aria-describedby'?: string; 'aria-invalid'?: boolean }) => ReactNode }) {
  const id = useId()
  const dit = erreur ?? aide
  return (
    <div className="champ">
      <label htmlFor={id}>{nom}</label>
      {children({ id, ...(dit ? { 'aria-describedby': `${id}-aide` } : {}), ...(erreur ? { 'aria-invalid': true } : {}) })}
      {dit && <p id={`${id}-aide`} className={erreur ? 'champ-erreur' : 'champ-aide'} role={erreur ? 'alert' : undefined}>{dit}</p>}
    </div>
  )
}

export function Erreur({ erreur, reessayer }: { erreur: Error; reessayer?: () => void }) {
  return (
    <div className="message message-erreur" role="alert">
      <p>{erreur.message}</p>
      {reessayer && <button type="button" className="lien" onClick={reessayer}>Réessayer</button>}
    </div>
  )
}

export function Squelette({ lignes = 6 }: { lignes?: number }) {
  return (
    <div className="squelette" role="status">
      <span className="lecteur">Chargement…</span>
      {Array.from({ length: lignes }, (_, i) => <i key={i} style={{ width: `${92 - ((i * 17) % 40)}%` }} />)}
    </div>
  )
}

export type Charge<T> = { donnee: T | null; erreur: Error | null; recharger: () => void }

/** Charge une donnée, annule la demande précédente et garde l'ancienne à l'écran pendant un rechargement. */
export function useCharge<T>(charger: (signal: AbortSignal) => Promise<T>, cle: string): Charge<T> {
  const [etat, setEtat] = useState<{ cle: string; donnee: T | null; erreur: Error | null }>({ cle, donnee: null, erreur: null })
  const [tour, setTour] = useState(0)
  useEffect(() => {
    const arret = new AbortController()
    charger(arret.signal).then(
      (donnee) => { if (!arret.signal.aborted) setEtat({ cle, donnee, erreur: null }) },
      (e: unknown) => { if (!arret.signal.aborted) setEtat({ cle, donnee: null, erreur: e instanceof Error ? e : new ErreurApi('Erreur inconnue.', 0) }) },
    )
    return () => arret.abort()
    // eslint-disable-next-line react-hooks/exhaustive-deps -- « cle » décrit tout ce dont dépend la demande
  }, [cle, tour])
  const aJour = etat.cle === cle
  return { donnee: aJour ? etat.donnee : null, erreur: aJour ? etat.erreur : null, recharger: () => setTour((t) => t + 1) }
}

export function useTitre(titre: string) {
  useEffect(() => { document.title = `${titre} | Audit IA Assurance` }, [titre])
}
