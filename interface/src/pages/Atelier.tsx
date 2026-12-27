import { AnimatePresence, motion } from 'motion/react'
import { useEffect, useRef, useState, type ComponentType } from 'react'
import { Link, Navigate, NavLink, useNavigate, useParams } from 'react-router'
import { appeler, type Audit, type Resume } from '../api'
import { FournisseurAudit, useAudit } from '../audit'
import { DECISIONS, nomVersion } from '../mots'
import { Erreur, Squelette, useCharge, useTitre } from '../ui'
import { Controler } from './Controler'
import { Decider } from './Decider'
import { ETAPES } from './etapes'
import { Evaluer } from './Evaluer'
import { Recenser } from './Recenser'
import { Surveiller } from './Surveiller'
import { Tester } from './Tester'

const PAGES: Record<string, ComponentType> = {
  recenser: Recenser, evaluer: Evaluer, controler: Controler, tester: Tester, decider: Decider, surveiller: Surveiller,
}

const JEUX: Record<string, string> = { final: 'premier jeu', 'final-2': 'second jeu' }

export function Atelier() {
  const { nom = '', etape = '' } = useParams()
  const page = ETAPES.find((e) => e.chemin === etape)
  const liste = useCharge((signal) => appeler<Resume[]>('/audits', { signal }), 'liste')
  const { donnee, erreur, recharger } = useCharge((signal) => appeler<Audit>(`/audits/${encodeURIComponent(nom)}`, { signal }), nom)
  const [garde, setGarde] = useState<{ nom: string; audit: Audit } | null>(null)
  const naviguer = useNavigate()
  const titre = useRef<HTMLHeadingElement>(null)
  const premiere = useRef(true)
  const nav = useRef<HTMLElement>(null)
  useTitre(page?.nom ?? 'Audit')

  // Pendant un rechargement, on garde l'audit affiché au lieu de vider l'écran.
  useEffect(() => { if (donnee) setGarde({ nom, audit: donnee }) }, [donnee, nom])
  // Sur téléphone, l'étape ouverte peut être hors de la bande : on la ramène au centre.
  useEffect(() => {
    const lien = nav.current?.querySelector<HTMLElement>('[aria-current=page]')
    if (lien) nav.current!.scrollLeft = lien.offsetLeft - (nav.current!.clientWidth - lien.offsetWidth) / 2
  }, [etape])
  useEffect(() => {
    if (premiere.current) { premiere.current = false; return }
    window.scrollTo(0, 0)
    titre.current?.focus({ preventScroll: true })
  }, [etape])

  if (!page) return <Navigate to={`/audits/${nom}/recenser`} replace />
  const audit = donnee ?? (garde?.nom === nom ? garde.audit : null)
  const Page = PAGES[page.chemin]!

  return (
    <>
      <header className="entete">
        <Link className="marque" to="/">Audit IA Assurance</Link>
        <label className="choix-audit">
          <span>Audit ouvert</span>
          <select value={nom} onChange={(e) => naviguer(`/audits/${e.target.value}/${page.chemin}`)}>
            {!liste.donnee?.some((a) => a.nom === nom) && <option value={nom}>{nom}</option>}
            {liste.donnee?.map((a) => <option key={a.nom} value={a.nom}>{nomVersion(a.version)}, {JEUX[a.jeu] ?? a.jeu} : {DECISIONS[a.decision].nom.toLowerCase()}</option>)}
          </select>
        </label>
      </header>
      <nav ref={nav} className="etapes-nav" aria-label="Étapes de l'audit">
        {ETAPES.map((e) => (
          <NavLink key={e.chemin} to={`/audits/${nom}/${e.chemin}`}>
            {({ isActive }) => <>{e.nom}{isActive && <motion.i layoutId="etape" transition={{ duration: 0.25, ease: 'easeOut' }} />}</>}
          </NavLink>
        ))}
      </nav>
      <main className="page atelier">
        <h1 ref={titre} tabIndex={-1}>{page.nom}</h1>
        <p className="chapo">{page.phrase}</p>
        {erreur ? <Erreur erreur={erreur} reessayer={recharger} /> : !audit ? <Squelette lignes={10} /> : (
          <FournisseurAudit key={nom} nom={nom} audit={audit} recharger={() => { recharger(); liste.recharger() }}>
            <motion.div key={etape} initial={{ opacity: 0, y: 10 }} animate={{ opacity: 1, y: 0 }} transition={{ duration: 0.24, ease: 'easeOut' }}><Page /></motion.div>
            <BarreBrouillon />
          </FournisseurAudit>
        )}
      </main>
    </>
  )
}

function BarreBrouillon() {
  const { modifie, conclusion, calcul, erreur, enregistrer, abandonner } = useAudit()
  const [envoi, setEnvoi] = useState(false)
  const [echec, setEchec] = useState<Error | null>(null)
  async function envoyer() {
    setEnvoi(true); setEchec(null)
    try { await enregistrer() } catch (e) { setEchec(e as Error) } finally { setEnvoi(false) }
  }
  const probleme = echec ?? erreur
  return (
    <AnimatePresence>
      {modifie && (
        <motion.div className="barre" role="region" aria-label="Modifications non enregistrées" initial={{ y: 80 }} animate={{ y: 0 }} exit={{ y: 80 }} transition={{ duration: 0.22, ease: 'easeOut' }}>
          <p aria-live="polite">
            {probleme ? <span className="champ-erreur">Non calculé : {probleme.message.split('\n')[0]}</span>
              : <>Modifications non enregistrées. Décision obtenue : <strong>{calcul ? 'calcul…' : DECISIONS[conclusion.decision].nom}</strong></>}
          </p>
          <button type="button" className="lien" onClick={abandonner} disabled={envoi}>Tout annuler</button>
          <button type="button" className="bouton" onClick={envoyer} disabled={envoi || calcul || erreur !== null}>{envoi ? 'Enregistrement…' : 'Enregistrer une version'}</button>
        </motion.div>
      )}
    </AnimatePresence>
  )
}

/** V1 et V2 n'ont pas de dossier de contrôle : leurs tests ont suffi à les refuser. */
export function SansDossier() {
  const { audit } = useAudit()
  return (
    <div className="message">
      <p><strong>{nomVersion(audit.scores.version)} n'a pas de fiche, de contrôles ni de notes de risques.</strong> {audit.decision.refus.length > 0 && 'Ses tests ont suffi à la refuser.'}</p>
      <p><Link className="lien" to="../tester" relative="path">Voir ses tests</Link></p>
    </div>
  )
}
