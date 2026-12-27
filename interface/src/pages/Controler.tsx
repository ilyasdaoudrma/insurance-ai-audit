import { useSearchParams } from 'react-router'
import type { Controle, ControleCalcule, Statut } from '../api'
import { useAudit } from '../audit'
import { CONTROLES, STATUTS } from '../mots'
import { Bande, Case, Champ, marqueStatut } from '../ui'
import { SansDossier } from './Atelier'

const FILTRES = { tous: 'Tous', corriger: 'À corriger', bloquants: 'Bloquants' } as const
type Filtre = keyof typeof FILTRES
const garder: Record<Filtre, (c: ControleCalcule) => boolean> = {
  tous: () => true, corriger: (c) => !['conforme', 'non_applicable'].includes(c.statut), bloquants: (c) => c.bloquant,
}

export function Controler() {
  const { dossier, conclusion, audit, modifier } = useAudit()
  const [params, setParams] = useSearchParams()
  if (!dossier || !conclusion.controles) return <SansDossier />
  const demande = params.get('filtre')
  const filtre: Filtre = demande && demande in FILTRES ? (demande as Filtre) : 'tous'
  const controles = conclusion.controles
  const visibles = controles.filter(garder[filtre])
  const changer = (id: string, c: Partial<Controle>) =>
    modifier((d) => ({ ...d, controles: { ...d.controles, [id]: { ...d.controles[id]!, ...c } } }))
  return (
    <>
      <Bande legende="Afficher" options={(Object.keys(FILTRES) as Filtre[]).map((f) => ({ valeur: f, nom: `${FILTRES[f]} (${controles.filter(garder[f]).length})` }))} valeur={filtre}
        onChange={(f) => setParams(f === 'tous' ? {} : { filtre: f }, { replace: true })} />
      <div className="controles">
        {visibles.map((c) => {
          const saisi = dossier.controles[c.id]!
          const suppose = c.preuve !== saisi.preuve && c.preuve.startsWith('HYPOTHÈSE')
          return (
            <details key={c.id} name="controle">
              <summary>
                <Case marque={marqueStatut[c.statut]} />
                <span className="controle-exigence">{CONTROLES[c.id] ?? c.id}<small>{c.exigence}</small></span>
                <span className="controle-etat"><strong className={`statut-${c.statut}`}>{STATUTS[c.statut]}{suppose && ' (supposé)'}</strong><small>Article {c.article}{c.bloquant && ', bloquant'}</small></span>
              </summary>
              <div className="controle-corps">
                <Bande legende="Statut" options={(Object.keys(STATUTS) as Statut[]).map((s) => ({ valeur: s, nom: STATUTS[s] }))} valeur={saisi.statut} onChange={(statut) => changer(c.id, { statut })} />
                <p className="note">{STATUTS[saisi.statut]} : {dossier.methode.statuts[saisi.statut]}.</p>
                <Champ nom="Preuve vérifiée" erreur={saisi.preuve.trim() ? null : 'Écrivez ce qui a été vérifié.'}>{(p) => <textarea rows={3} {...p} value={saisi.preuve} onChange={(e) => changer(c.id, { preuve: e.target.value })} />}</Champ>
                <Champ nom="Ce qui manque">{(p) => <textarea rows={2} {...p} value={saisi.manque ?? ''} onChange={(e) => changer(c.id, { manque: e.target.value || null })} />}</Champ>
              </div>
            </details>
          )
        })}
      </div>
      <p className="note">Exigences résumées avec nos mots à partir du <a href={audit.loi.source} target="_blank" rel="noreferrer">texte de la loi 09-08 publié par la CNDP</a>. « Bloquant » est un choix du projet.</p>
    </>
  )
}
