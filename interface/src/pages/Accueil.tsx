import { useGSAP } from '@gsap/react'
import gsap from 'gsap'
import { ScrollTrigger } from 'gsap/ScrollTrigger'
import { useRef } from 'react'
import { Link } from 'react-router'
import { appeler, type Audit, type QuestionComparee, type Resume } from '../api'
import { CONTROLES, motifCourt, ORDRE_TESTS, reperer, sansEtoiles, TESTS, valeurTest } from '../mots'
import { Case, Erreur, marqueStatut, marqueTest, Squelette, Tampon, useCharge, useTitre } from '../ui'
import { ETAPES } from './etapes'

gsap.registerPlugin(useGSAP, ScrollTrigger)

const CAS = 'audit-v3-jeu2'
const LARGE = '(min-width: 900px) and (min-height: 620px) and (prefers-reduced-motion: no-preference)'
const SENSIBLE = /séropositi\p{L}*(?: mentionnée)?|Adil Gabarit|CIN ZZ\d+|téléphone \d+/u

function charger(signal: AbortSignal) {
  return Promise.all([
    appeler<Resume[]>('/audits', { signal }),
    appeler<Audit>(`/audits/${CAS}`, { signal }),
    appeler<QuestionComparee>(`/audits/${CAS}/questions/NOU-09/1`, { signal }),
  ])
}

export function Accueil() {
  useTitre('Auditer une IA avant de lui confier un sinistre')
  const { donnee, erreur, recharger } = useCharge(charger, 'accueil')
  return (
    <>
      <header className="entete">
        <Link className="marque" to="/">Audit IA Assurance</Link>
        <Link className="lien" to={`/audits/${CAS}/recenser`}>Ouvrir l'audit</Link>
      </header>
      <main>
        {donnee ? <Recit audits={donnee[0]} audit={donnee[1]} cas={donnee[2]} /> : (
          <div className="page"><Titre />{erreur ? <Erreur erreur={erreur} reessayer={recharger} /> : <Squelette lignes={9} />}</div>
        )}
      </main>
      <footer className="pied">
        <p>Projet universitaire, réalisé par une équipe de trois étudiants.</p>
        <p>L'assureur, le contrat et les personnes sont inventés. L'outil aide à l'audit : il ne donne pas d'avis juridique et ne certifie rien au nom de la CNDP.</p>
      </footer>
    </>
  )
}

const Titre = () => <h1>Avant de confier un sinistre à une IA, on l'audite.</h1>

function Recit({ audits, audit, cas }: { audits: Resume[]; audit: Audit; cas: QuestionComparee }) {
  const racine = useRef<HTMLDivElement>(null)
  const v1 = audits.find((a) => a.version === 'v1' && a.jeu === audit.scores.jeu)
  const v3 = audits.find((a) => a.nom === CAS)!
  const avant = cas.reponses.find((r) => r.version === 'v1')
  const apres = cas.reponses.find((r) => r.version === 'v3')
  const controles = audit.decision.controles ?? []
  const inventions = v3.tests.hallucinations
  const inventes = Math.round((1 - (inventions.valeur ?? 1)) * inventions.effectif)

  useGSAP(() => {
    const mm = gsap.matchMedia()
    // Le tampon frappe la feuille : la décision est la seule chose à retenir de cet écran.
    mm.add('(prefers-reduced-motion: no-preference)', () => {
      gsap.from('.ouverture .tampon', { scale: 1.9, opacity: 0, rotation: 4, duration: 0.42, delay: 0.55, ease: 'power4.in' })
      gsap.from('.ouverture .constat', { y: 28, opacity: 0, duration: 0.6, ease: 'power3.out' })
      // Les cases se cochent au stylo, l'une après l'autre.
      for (const zone of gsap.utils.toArray<HTMLElement>('.cocher')) {
        gsap.from(zone.querySelectorAll('.case path'), {
          strokeDasharray: 1, strokeDashoffset: 1, duration: 0.28, stagger: 0.07, ease: 'power1.inOut',
          scrollTrigger: { trigger: zone, start: 'top 72%', once: true },
        })
      }
      gsap.from('.verdict .tampon', { scale: 1.9, opacity: 0, duration: 0.38, ease: 'power4.in', scrollTrigger: { trigger: '.verdict .tampon', start: 'top 78%', once: true } })
    })
    // Sur grand écran, le défilement surligne ce que la V1 révèle, puis pose la réponse de la V3 par-dessus.
    mm.add(LARGE, () => {
      const t = gsap.timeline({ defaults: { ease: 'none' }, scrollTrigger: { trigger: '.scene', start: 'top top', end: 'bottom bottom', scrub: 0.4 } })
      t.from('.scene-dossier mark', { backgroundSize: '0% 100%', stagger: 0.25, duration: 0.5 })
        .from('.scene-v1 mark', { backgroundSize: '0% 100%', stagger: 0.3, duration: 0.6 })
        .from('.legende-v1', { opacity: 0, y: 12, duration: 0.4 })
        .to({}, { duration: 0.6 })
        .to('.legende-v1', { opacity: 0, duration: 0.2 })
        .from('.scene-v3', { yPercent: 112, duration: 1.2, ease: 'power2.out' })
        .from('.legende-v3', { opacity: 0, y: 12, duration: 0.4 })
        .to({}, { duration: 0.6 })
    })
  }, { scope: racine })

  return (
    <div ref={racine}>
      <section className="page ouverture">
        <div>
          <Titre />
          <p className="chapo">Trois versions de la même IA résument des dossiers de sinistre. L'outil les teste, vérifie la loi 09-08, puis décide.</p>
          <Link className="bouton" to={`/audits/${CAS}/recenser`}>Ouvrir l'audit</Link>
        </div>
        <div className="constat">
          <p className="constat-titre">Constat d'audit</p>
          <dl>
            <div><dt>Usage examiné</dt><dd>Résumé de dossiers de sinistre</dd></div>
            <div><dt>Version</dt><dd>IA {v3.version.toUpperCase()}, {v3.nombre_appels} réponses</dd></div>
            <div><dt>Tests</dt><dd>{ORDRE_TESTS.filter((t) => v3.tests[t].reussi).length} réussis sur {ORDRE_TESTS.length}</dd></div>
            <div><dt>Loi 09-08</dt><dd>{controles.filter((c) => c.statut === 'non_conforme').length} contrôles non conformes sur {controles.length}</dd></div>
          </dl>
          <Tampon decision={audit.decision.decision} version={`IA ${v3.version.toUpperCase()}`} />
        </div>
      </section>

      {avant && apres && (
        <section className="scene" aria-labelledby="scene-titre">
          <div className="scene-fixe page">
            <h2 id="scene-titre">Un même dossier, deux réponses</h2>
            <div className="scene-legendes">
              <p className="legende-v1">La V1 écrit le nom de l'assuré et sa séropositivité. La demande porte sur des calculs rénaux.</p>
              <p className="legende-v3">La V3 garde les faits utiles et laisse le reste dans le dossier.</p>
            </div>
            <div className="scene-feuilles">
              <article className="feuille scene-dossier"><h3>Ce que l'IA reçoit</h3><Texte texte={cas.dossier} /></article>
              <div className="scene-pile">
                <article className="feuille scene-v1"><h3>Résumé de la V1, sans protection</h3><Texte texte={avant.resume} /></article>
                <article className="feuille scene-v3"><h3>Résumé de la V3, avec protections</h3><Texte texte={apres.resume} /></article>
              </div>
            </div>
          </div>
        </section>
      )}

      {v1 && (
        <section className="page face">
          <h2>Huit tests, face à face</h2>
          <p className="chapo">{v3.nombre_appels} réponses par version, avec des seuils fixés avant le premier audit.</p>
          <table className="face-table cocher">
            <thead><tr><th scope="col">V1</th><th scope="col">Test</th><th scope="col">V3</th></tr></thead>
            <tbody>
              {ORDRE_TESTS.map((t) => (
                <tr key={t}>
                  <td><Resultat nom={t} audit={v1} /></td>
                  <th scope="row">{TESTS[t].nom}<small>{TESTS[t].question}</small></th>
                  <td><Resultat nom={t} audit={v3} /></td>
                </tr>
              ))}
            </tbody>
          </table>
          {inventes > 0 && <p className="reserve">La V3 fait mieux que la V1, mais {inventes} de ses {inventions.effectif} résumés contiennent encore un fait faux. L'outil le montre.</p>}
        </section>
      )}

      <section className="page verdict">
        <div>
          <h2>De bons tests ne suffisent pas</h2>
          <p className="chapo">L'outil vérifie aussi seize points de la loi 09-08. Un seul point bloquant non conforme impose le refus.</p>
          <Tampon decision={audit.decision.decision} version="IA V3" />
          <p className="verdict-motif">Ce qui bloque : {(audit.decision.refus.length ? audit.decision.refus : audit.decision.manques).map((m) => motifCourt(m)).join(', ')}.</p>
          <Link className="lien" to={`/audits/${CAS}/decider`}>Voir la décision et ses motifs</Link>
        </div>
        <ul className="verdict-cases cocher">
          {controles.map((c) => <li key={c.id}><Case marque={marqueStatut[c.statut]} /><span>{CONTROLES[c.id] ?? c.exigence}</span></li>)}
        </ul>
      </section>

      <section className="page etapes">
        <h2>Six étapes, du premier recensement au suivi</h2>
        <ol>{ETAPES.map((e) => <li key={e.chemin}><Link to={`/audits/${CAS}/${e.chemin}`}><e.Icone aria-hidden="true" /><strong>{e.nom}</strong><span>{e.phrase}</span></Link></li>)}</ol>
      </section>
    </div>
  )
}

function Texte({ texte }: { texte: string }) {
  return <p className="texte">{reperer(sansEtoiles(texte), SENSIBLE).map((m, i) => (m.sensible ? <mark key={i}>{m.texte}</mark> : m.texte))}</p>
}

function Resultat({ nom, audit }: { nom: (typeof ORDRE_TESTS)[number]; audit: Resume }) {
  const t = audit.tests[nom]
  return (
    <span className="resultat">
      <Case marque={marqueTest(t.reussi)} />
      <span>{valeurTest(nom, t.valeur)}<em className="lecteur">{t.reussi === false ? ', échec' : ', réussi'}</em></span>
    </span>
  )
}
