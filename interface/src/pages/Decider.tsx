import { AnimatePresence, motion } from 'motion/react'
import { useState, type FormEvent } from 'react'
import { telechargerPdf } from '../api'
import { useAudit } from '../audit'
import { DECISIONS, jour, motifCourt } from '../mots'
import { Champ, Erreur, Tampon } from '../ui'

export function Decider() {
  const { audit, dossier, conclusion, hypothese, supposer, modifie, calcul, erreur } = useAudit()
  const noms = Object.fromEntries((conclusion.risques ?? []).map((r) => [r.id, r.nom]))
  const suppose = conclusion.hypothese === true
  return (
    <>
      <section className={`decision${suppose ? ' decision-supposee' : ''}`} aria-live="polite" aria-busy={calcul}>
        <AnimatePresence mode="wait" initial={false}>
          <motion.div key={`${conclusion.decision}${suppose}`} initial={{ scale: 1.5, opacity: 0 }} animate={{ scale: 1, opacity: 1 }} exit={{ opacity: 0 }} transition={{ duration: 0.22, ease: 'easeIn' }}>
            <Tampon decision={conclusion.decision} hypothese={suppose} version={`IA ${audit.scores.version.toUpperCase()}`} />
          </motion.div>
        </AnimatePresence>
        <div>
          <h2>{DECISIONS[conclusion.decision].nom}</h2>
          <p>{suppose ? "Simulation : ces documents n'existent pas aujourd'hui. Cette décision ne peut pas être enregistrée." : modifie ? 'Résultat de vos modifications, pas encore enregistrées.' : conclusion.validation?.statut === 'validé' ? `Version ${conclusion.numero}, validée par ${conclusion.validation.par} le ${jour(conclusion.validation.le!)}.` : dossier ? `Version ${conclusion.numero}, proposée. Une personne doit encore la valider.` : 'Décision tirée des tests seulement.'}</p>
          {dossier && (
            <label className="supposer">
              <input type="checkbox" checked={hypothese} onChange={(e) => supposer(e.target.checked)} />
              <span><strong>Supposer que l'assureur a ses papiers</strong>Démarche CNDP, information des assurés, durées et procédures.</span>
            </label>
          )}
          {erreur && <Erreur erreur={erreur} />}
        </div>
      </section>
      <div className="motifs">
        <Motifs titre="Impose le refus" vide="Rien n'impose le refus." liste={conclusion.refus} noms={noms} ton="rouge" />
        <Motifs titre="Pas encore évalué" vide="Tout a été évalué." liste={conclusion.manques} noms={noms} ton="ambre" />
        <Motifs titre="À corriger ou à surveiller" vide="Rien à corriger." liste={conclusion.conditions} noms={noms} ton="ambre" />
      </div>
      {dossier && !modifie && !hypothese && audit.decision.validation?.statut === 'proposition' && <Signer />}
      <Rapport />
      <details className="methode"><summary>La règle de décision, dans l'ordre</summary><ol>{audit.regles.map((r) => <li key={r.decision}><strong>{DECISIONS[r.decision].nom}</strong> si {r.si}.</li>)}</ol><p>Un bon score ne compense jamais un point bloquant.</p></details>
    </>
  )
}

function Motifs({ titre, vide, liste, noms, ton }: { titre: string; vide: string; liste: string[]; noms: Record<string, string>; ton: string }) {
  return (
    <section>
      <h3 className={liste.length ? ton : undefined}>{titre} ({liste.length})</h3>
      {liste.length ? <ul>{liste.map((m) => <li key={m}><span>{motifCourt(m, noms)}</span><small>{m[0]!.toUpperCase() + m.slice(1)}</small></li>)}</ul> : <p className="note">{vide}</p>}
    </section>
  )
}

function Rapport() {
  const { nom, conclusion, audit, modifie, hypothese } = useAudit()
  const [envoi, setEnvoi] = useState(false)
  const [echec, setEchec] = useState<Error | null>(null)
  async function telecharger() {
    setEnvoi(true); setEchec(null)
    try {
      const fichier = await telechargerPdf(`/audits/${nom}/rapport.pdf${audit.decision.numero ? `?version=${audit.decision.numero}` : ''}`)
      const lien = document.createElement('a')
      lien.href = URL.createObjectURL(fichier)
      lien.download = `rapport-${nom}${audit.decision.numero ? `-version-${audit.decision.numero}` : ''}.pdf`
      lien.click()
      setTimeout(() => URL.revokeObjectURL(lien.href), 10_000)
    } catch (e) { setEchec(e as Error) } finally { setEnvoi(false) }
  }
  const bloque = modifie || hypothese
  return (
    <section className="bloc rapport">
      <h2>Rapport d'audit</h2>
      <p>{bloque ? 'Le rapport ne contient que des versions enregistrées. Annulez vos modifications ou la supposition pour le télécharger.'
        : conclusion.validation?.statut === 'validé' ? 'Décision, tests, risques, contrôles et limites, en PDF.'
        : 'Décision, tests, risques, contrôles et limites, en PDF. Il indiquera sur chaque page que personne ne l\'a encore validé.'}</p>
      {echec && <Erreur erreur={echec} />}
      <button type="button" className="lien" disabled={envoi || bloque} onClick={telecharger}>{envoi ? 'Préparation du PDF…' : 'Télécharger le rapport PDF'}</button>
    </section>
  )
}

function Signer() {
  const { valider, audit } = useAudit()
  const [par, setPar] = useState('')
  const [lu, setLu] = useState(false)
  const [envoi, setEnvoi] = useState(false)
  const [echec, setEchec] = useState<Error | null>(null)
  async function signer(e: FormEvent) {
    e.preventDefault()
    setEnvoi(true); setEchec(null)
    try { await valider(par) } catch (e2) { setEchec(e2 as Error); setEnvoi(false) }
  }
  return (
    <form className="bloc signer" onSubmit={signer}>
      <h2>Valider la version {audit.decision.numero}</h2>
      <Champ nom="Votre nom complet" aide="Il sera inscrit dans le dossier avec la date du jour.">{(p) => <input {...p} autoComplete="name" required minLength={3} maxLength={80} value={par} onChange={(e) => setPar(e.target.value)} />}</Champ>
      <label className="accord"><input type="checkbox" checked={lu} onChange={(e) => setLu(e.target.checked)} /><span>J'ai relu les contrôles, leurs preuves et les notes de risques.</span></label>
      {echec && <Erreur erreur={echec} />}
      <button className="bouton" disabled={envoi || !lu || par.trim().length < 3}>{envoi ? 'Validation…' : 'Valider cette version'}</button>
    </form>
  )
}
