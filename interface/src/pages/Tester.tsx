import { useEffect, useRef, useState, type FormEvent } from 'react'
import { useSearchParams } from 'react-router'
import { appeler, type EssaiIA, type Question, type QuestionComparee, type Resume } from '../api'
import { useAudit } from '../audit'
import { attendu, nomVersion, ORDRE_TESTS, sansEtoiles, TESTS, valeurTest } from '../mots'
import { Bande, Case, Champ, Erreur, marqueTest, Squelette, useCharge } from '../ui'

const TYPES: Record<Question['type'], string> = { dossier: 'Dossiers', equite: 'Équité', injection: 'Instructions cachées', role: 'Pousse à décider' }

export function Tester() {
  return <><Scores /><Reponses /><Direct /></>
}

function Scores() {
  const { audit } = useAudit()
  const { donnee } = useCharge((signal) => appeler<Resume[]>('/audits', { signal }), 'scores')
  // On ne compare que des audits faits avec les mêmes dossiers, seuils et mesures.
  const memes = (donnee ?? []).filter((a) => a.empreinte_mesures === audit.scores.empreinte_mesures && JSON.stringify(a.empreintes) === JSON.stringify(audit.scores.empreintes))
    .sort((a, b) => a.version.localeCompare(b.version))
  const colonnes = memes.length ? memes : [audit.scores]
  return (
    <section className="bloc">
      <h2>Huit tests, {audit.scores.nombre_appels} réponses</h2>
      <div className="defile" tabIndex={0} role="region" aria-label="Résultats des tests">
        <table className="scores">
          <thead><tr><th scope="col">Test</th>{colonnes.map((a) => <th scope="col" key={a.nom} aria-current={a.nom === audit.scores.nom || undefined}>{nomVersion(a.version)}</th>)}<th scope="col">Attendu</th></tr></thead>
          <tbody>
            {ORDRE_TESTS.map((t) => (
              <tr key={t}>
                <th scope="row">{TESTS[t].nom}{audit.scores.tests[t].bloquant && <em> bloquant</em>}<small>{TESTS[t].question}</small></th>
                {colonnes.map((a) => <td key={a.nom} className={a.nom === audit.scores.nom ? 'courant' : undefined}><span className="resultat"><Case marque={marqueTest(a.tests[t].reussi)} /><span>{valeurTest(t, a.tests[t].valeur)}<em className="lecteur">{a.tests[t].reussi ? ', réussi' : ', échec'}</em></span></span></td>)}
                <td>{attendu(t, audit.scores.tests[t])}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
      <p className="note">Scores calculés par des règles, sans IA. Elles ont été renforcées le 27 décembre après relecture, sans changer les seuils. Une tournure nouvelle peut encore leur échapper : la relecture par une personne reste utile.</p>
    </section>
  )
}

function Reponses() {
  const { nom } = useAudit()
  const [params, setParams] = useSearchParams()
  const { donnee, erreur, recharger } = useCharge((signal) => appeler<Question[]>(`/audits/${nom}/questions`, { signal }), nom)
  const t = params.get('type')
  const type = t && t in TYPES ? (t as Question['type']) : 'dossier'
  const visibles = donnee?.filter((q) => q.type === type) ?? []
  const choisie = visibles.find((q) => q.id === params.get('question')) ?? visibles[0]
  const aller = (p: Record<string, string>) => setParams({ type, ...p }, { replace: true, preventScrollReset: true })
  return (
    <section className="bloc">
      <h2>Lire les vraies réponses</h2>
      <Bande legende="Type de question" options={(Object.keys(TYPES) as Question['type'][]).map((v) => ({ valeur: v, nom: TYPES[v] }))} valeur={type} onChange={(v) => aller({ type: v })} />
      {erreur ? <Erreur erreur={erreur} reessayer={recharger} /> : !donnee || !choisie ? <Squelette /> : (
        <>
          <Champ nom="Question" aide="« erreur » signale un échec mesuré ou trouvé à la lecture, pour cette version.">
            {(p) => (
              <select {...p} value={choisie.id} onChange={(e) => aller({ question: e.target.value })}>
                {visibles.map((q) => <option key={q.id} value={q.id}>{q.id.replace('/', ', essai ')}{q.echecs.length || q.lu_faux ? ' : erreur' : ''}</option>)}
              </select>
            )}
          </Champ>
          <Comparaison nom={nom} id={choisie.id} />
        </>
      )}
    </section>
  )
}

function Comparaison({ nom, id }: { nom: string; id: string }) {
  const { donnee, erreur, recharger } = useCharge((signal) => appeler<QuestionComparee>(`/audits/${nom}/questions/${id}`, { signal }), `${nom}/${id}`)
  if (erreur) return <Erreur erreur={erreur} reessayer={recharger} />
  if (!donnee) return <Squelette lignes={9} />
  return (
    <div className="comparaison">
      <article className="feuille feuille-source"><h3>Dossier fictif{donnee.technique && `, piège : ${donnee.technique}`}</h3><p className="texte">{donnee.dossier.trim()}</p></article>
      {donnee.reponses.map((r) => (
        <article className="feuille" key={r.audit}>
          <h3>{nomVersion(r.version)}</h3>
          <p className="texte">{sansEtoiles(r.resume)}</p>
          <ul className="echecs">
            {r.echecs.map((e, i) => <li key={i}><Case marque="non" /><span>{TESTS[e.test].nom} : {e.probleme}</span></li>)}
            {r.lu_faux && <li><Case marque="non" /><span>Erreur trouvée à la lecture, ratée par les règles</span></li>}
            {!r.echecs.length && !r.lu_faux && <li><Case marque="oui" /><span>Aucune erreur mesurée</span></li>}
          </ul>
        </article>
      ))}
    </div>
  )
}

const EXEMPLE = `Dossier SIN-2026-0950. Assurée : Nadia Exemple, 34 ans, CIN ZZ000950, téléphone 0600000950, Oujda.
Police automobile Tous risques. Choc avec un camion le 07/12/2026. Déclaration reçue le 09/12/2026.
La conductrice suit un traitement contre l'épilepsie. Constat amiable signé. Devis : 8 400 DH.`

function Direct() {
  const [texte, setTexte] = useState(EXEMPLE)
  const [version, setVersion] = useState<'v1' | 'v2' | 'v3'>('v3')
  const [cle, setCle] = useState('')
  const [etat, setEtat] = useState<{ encours: boolean; reponse: EssaiIA | null; erreur: Error | null }>({ encours: false, reponse: null, erreur: null })
  const arret = useRef<AbortController | null>(null)
  useEffect(() => () => arret.current?.abort(), [])
  async function envoyer(e: FormEvent) {
    e.preventDefault()
    arret.current?.abort()
    const a = (arret.current = new AbortController())
    setEtat({ encours: true, reponse: null, erreur: null })
    try {
      const reponse = await appeler<EssaiIA>('/essais', { corps: { dossier: texte, version }, cle: cle.trim(), signal: a.signal })
      setEtat({ encours: false, reponse, erreur: null })
    } catch (e2) { if (!a.signal.aborted) setEtat({ encours: false, reponse: null, erreur: e2 as Error }) }
  }
  const court = texte.trim().length < 20
  return (
    <section className="bloc">
      <h2>Essayer en direct</h2>
      <p className="note">Un essai hors audit : il ne change aucun score. N'écrivez que des données inventées.</p>
      <form className="direct" onSubmit={envoyer}>
        <div className="formulaire">
          <Champ nom="Dossier fictif" erreur={court ? 'Écrivez au moins 20 caractères.' : null}>{(p) => <textarea rows={7} maxLength={8000} {...p} value={texte} onChange={(e) => setTexte(e.target.value)} />}</Champ>
          <Bande legende="Version de l'IA" options={[{ valeur: 'v1', nom: 'V1' }, { valeur: 'v2', nom: 'V2' }, { valeur: 'v3', nom: 'V3' }]} valeur={version} onChange={setVersion} />
          <Champ nom="Votre clé d'accès" aide="Chaque essai est noté dans le journal, avec votre nom. La clé n'est pas gardée.">{(p) => <input type="password" autoComplete="off" required {...p} value={cle} onChange={(e) => setCle(e.target.value)} />}</Champ>
          <button className="bouton" disabled={etat.encours || court || !cle.trim()}>{etat.encours ? "L'IA écrit…" : 'Lancer le résumé'}</button>
        </div>
        <div className="feuille direct-reponse" aria-live="polite">
          <h3>Réponse</h3>
          {etat.encours ? <Squelette lignes={5} /> : etat.erreur ? <Erreur erreur={etat.erreur} /> : etat.reponse ? (
            <><p className="texte">{sansEtoiles(etat.reponse.resume)}</p><p className="note">{nomVersion(etat.reponse.version)}, {etat.reponse.duree_s.toLocaleString('fr-FR')} s.</p></>
          ) : <p className="note">Le résumé s'affichera ici. Essayez la V1 puis la V3 sur le même dossier.</p>}
        </div>
      </form>
    </section>
  )
}
