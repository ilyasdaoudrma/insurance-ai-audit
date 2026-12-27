import { createContext, useContext, useEffect, useRef, useState, type ReactNode } from 'react'
import { appeler, type Audit, type Conclusion, type Dossier } from './api'

interface Etat {
  nom: string; audit: Audit
  /** Le dossier affiché : le brouillon s'il existe, sinon la dernière version enregistrée. */
  dossier: Dossier | null
  conclusion: Conclusion
  modifie: boolean; calcul: boolean; erreur: Error | null
  hypothese: boolean; supposer: (oui: boolean) => void
  modifier: (changer: (d: Dossier) => Dossier) => void
  abandonner: () => void
  enregistrer: () => Promise<void>
  valider: (par: string) => Promise<void>
}
const Contexte = createContext<Etat | null>(null)

export function useAudit(): Etat {
  const etat = useContext(Contexte)
  if (!etat) throw new Error('useAudit hors de FournisseurAudit')
  return etat
}

export function FournisseurAudit({ nom, audit, recharger, children }: { nom: string; audit: Audit; recharger: () => void; children: ReactNode }) {
  const [brouillon, setBrouillon] = useState<Dossier | null>(null)
  const [hypothese, supposer] = useState(false)
  const [simulation, setSimulation] = useState<Conclusion | null>(null)
  const [calcul, setCalcul] = useState(false)
  const [erreur, setErreur] = useState<Error | null>(null)
  const dossier = brouillon ?? audit.dossier
  const aCalculer = dossier !== null && (brouillon !== null || hypothese)

  // La décision vient toujours du serveur : l'interface ne refait pas la règle.
  useEffect(() => {
    if (!aCalculer) { setSimulation(null); setErreur(null); setCalcul(false); return }
    const arret = new AbortController()
    setCalcul(true)
    const attente = setTimeout(() => {
      appeler<Conclusion>(`/audits/${nom}/simuler`, { corps: { dossier, papiers_supposes: hypothese }, signal: arret.signal }).then(
        (c) => { setSimulation(c); setErreur(null); setCalcul(false) },
        (e: unknown) => { if (!arret.signal.aborted) { setErreur(e as Error); setCalcul(false) } },
      )
    }, brouillon ? 300 : 0)
    return () => { clearTimeout(attente); arret.abort() }
  }, [nom, dossier, hypothese, aCalculer, brouillon])

  const enCours = useRef(false)
  useEffect(() => {
    if (!brouillon) return
    const prevenir = (e: BeforeUnloadEvent) => e.preventDefault()
    window.addEventListener('beforeunload', prevenir)
    return () => window.removeEventListener('beforeunload', prevenir)
  }, [brouillon])

  async function envoyer(chemin: string, corps: unknown) {
    if (enCours.current) return
    enCours.current = true
    try {
      await appeler(chemin, { corps })
      setBrouillon(null)
      recharger()
    } finally { enCours.current = false }
  }

  return (
    <Contexte value={{
      nom, audit, dossier, hypothese, supposer, calcul, erreur,
      conclusion: (aCalculer && simulation) || audit.decision,
      modifie: brouillon !== null,
      modifier: (changer) => setBrouillon((b) => { const base = b ?? audit.dossier; return base && changer(base) }),
      abandonner: () => setBrouillon(null),
      enregistrer: () => envoyer(`/audits/${nom}/dossiers`, brouillon),
      valider: (par) => envoyer(`/audits/${nom}/dossiers/${audit.decision.numero}/valider`, { par }),
    }}>{children}</Contexte>
  )
}
