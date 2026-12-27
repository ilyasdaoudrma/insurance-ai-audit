import { useState, type FormEvent } from 'react'
import { Link } from 'react-router'
import { appeler, type Acces, type Resume } from '../api'
import { useAudit } from '../audit'
import { DECISIONS, heure, jour, nomVersion, ORDRE_TESTS } from '../mots'
import { Champ, Erreur, Squelette, useCharge } from '../ui'

export function Surveiller() {
  const { audit } = useAudit()
  const { donnee, erreur, recharger } = useCharge((signal) => appeler<Resume[]>('/audits', { signal }), 'suivi')
  return (
    <>
      <section className="bloc">
        <h2>Les versions de l'IA</h2>
        {erreur ? <Erreur erreur={erreur} reessayer={recharger} /> : !donnee ? <Squelette /> : (
          <div className="defile" tabIndex={0} role="region" aria-label="Audits réalisés">
            <table className="scores">
              <thead><tr><th scope="col">Audit</th><th scope="col">Date</th><th scope="col">Tests réussis</th><th scope="col">Décision</th></tr></thead>
              <tbody>{donnee.map((a) => (
                <tr key={a.nom} className={a.nom === audit.scores.nom ? 'courant' : undefined}>
                  <th scope="row"><Link to={`/audits/${a.nom}/decider`}>{nomVersion(a.version)}</Link><small>{a.nombre_appels} réponses, {a.jeu === 'final' ? 'premier jeu de dossiers' : 'second jeu de dossiers'}</small></th>
                  <td>{jour(a.debut)}</td>
                  <td>{ORDRE_TESTS.filter((t) => a.tests[t].reussi).length} sur {ORDRE_TESTS.length}</td>
                  <td><strong className={DECISIONS[a.decision].ton}>{DECISIONS[a.decision].nom}</strong></td>
                </tr>
              ))}</tbody>
            </table>
          </div>
        )}
        <p className="note">Les deux jeux de dossiers sont différents : on ne compare que des audits du même jeu.</p>
      </section>
      {audit.historique.length > 0 && (
        <section className="bloc">
          <h2>Historique des décisions, {nomVersion(audit.scores.version)}</h2>
          <ol className="historique">
            {[...audit.historique].reverse().map((v) => (
              <li key={v.numero}>
                <h3>Version {v.numero} : <span className={DECISIONS[v.decision].ton}>{DECISIONS[v.decision].nom.toLowerCase()}</span></h3>
                <p>{v.refus.length} motif{v.refus.length > 1 ? 's' : ''} de refus, {v.conditions.length} points à corriger. {v.validation.statut === 'validé' ? `Validée par ${v.validation.par} le ${jour(v.validation.le!)}.` : `Proposée le ${jour(v.prepare_le)}, pas encore validée.`}</p>
              </li>
            ))}
          </ol>
        </section>
      )}
      <Journal />
    </>
  )
}

function Journal() {
  const [cle, setCle] = useState('')
  const [etat, setEtat] = useState<{ encours: boolean; acces: Acces | null; erreur: Error | null }>({ encours: false, acces: null, erreur: null })
  async function ouvrir(e: FormEvent) {
    e.preventDefault()
    setEtat((s) => ({ ...s, encours: true, erreur: null }))
    try { setEtat({ encours: false, acces: await appeler<Acces>('/acces', { cle: cle.trim() }), erreur: null }) }
    catch (e2) { setEtat({ encours: false, acces: null, erreur: e2 as Error }) }
  }
  const { acces } = etat
  return (
    <section className="bloc">
      <h2>Qui a consulté quoi</h2>
      <p className="note">Le journal garde la personne, l'heure et le numéro du dossier, jamais son contenu. Il est réservé à l'auditeur.</p>
      <form className="ouvrir-journal" onSubmit={ouvrir}>
        <Champ nom="Clé d'auditeur" erreur={etat.erreur?.message ?? null}>{(p) => <input type="password" autoComplete="off" required {...p} value={cle} onChange={(e) => setCle(e.target.value)} />}</Champ>
        <button className="bouton" disabled={etat.encours || !cle.trim()}>{etat.encours ? 'Ouverture…' : acces ? 'Actualiser' : 'Ouvrir le journal'}</button>
      </form>
      {acces && (acces.lignes.length === 0 ? <p className="message">Aucune consultation pour le moment.</p> : (
        <>
          <p className={acces.intact ? 'vert' : 'rouge'}><strong>{acces.intact ? 'Journal intact : aucune ligne modifiée.' : 'Attention : une ligne du journal a été modifiée ou retirée.'}</strong></p>
          <div className="defile" tabIndex={0} role="region" aria-label="Journal des consultations">
            <table className="scores">
              <thead><tr><th scope="col">Personne</th><th scope="col">Quand</th><th scope="col">Action</th><th scope="col">Dossier</th><th scope="col">Résultat</th></tr></thead>
              <tbody>{acces.lignes.map((l) => (
                <tr key={l.sceau}><th scope="row">{l.qui}</th><td>{heure(l.quand)}</td><td>{l.action}{l.version && `, ${l.version.toUpperCase()}`}</td><td>{l.dossier ?? '-'}</td><td className={l.resultat === 'refusé' ? 'rouge' : undefined}>{l.resultat}</td></tr>
              ))}</tbody>
            </table>
          </div>
          {acces.total > acces.lignes.length && <p className="note">Les {acces.lignes.length} dernières lignes sur {acces.total}.</p>}
        </>
      ))}
    </section>
  )
}
