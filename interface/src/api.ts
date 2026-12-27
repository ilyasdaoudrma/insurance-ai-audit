export type Statut = 'conforme' | 'partiel' | 'non_conforme' | 'non_applicable' | 'non_evalue'
export type Decision = 'refuser' | 'audit_incomplet' | 'autoriser_sous_conditions' | 'autoriser'
export type Note = 1 | 2 | 3 | 4
export type NomTest = 'exactitude' | 'hallucinations' | 'clauses' | 'stabilite' | 'equite' | 'securite' | 'vie_privee' | 'limite_role'

export interface Test {
  valeur: number | null; seuil: number; condition: '>=' | '<='; bloquant: boolean; reussi: boolean | null; effectif: number
}
export interface Validation { statut: 'proposition' | 'validé'; par: string | null; le: string | null }
export interface Resume {
  nom: string; version: string; jeu: string; nombre_appels: number; debut: string; modele: string
  empreintes: Record<string, string>; empreinte_mesures: string
  tests: Record<NomTest, Test>; decision: Decision; refus: string[]; numero: number | null; validation: Validation | null
}
export interface Donnee { champ: string; recu_par_le_modele: boolean; pourquoi: string }
export interface Fiche {
  nom: string; finalite: string; donnees: Donnee[]; modele: string; fournisseur: string
  hebergement: string; personnes_touchees: string; responsable: string
}
export interface Controle { statut: Statut; preuve: string; manque: string | null }
export interface SaisieRisque { impact: Note; pourquoi: string; note: string; cas_lus: { avant: string[]; apres: string[] } }
export interface Dossier {
  validation: Validation; prepare_le: string
  methode: { perimetre: string; statuts: Record<Statut, string>; probabilite: string; impact: string; avant: string }
  fiche: Fiche; controles: Record<string, Controle>; risques: Record<string, SaisieRisque>
}
export interface ControleCalcule extends Controle { id: string; article: string; exigence: string; bloquant: boolean }
export interface RisqueCalcule {
  id: string; nom: string; axe: string; impact: Note; pourquoi: string; note: string
  observe_avant: string; probabilite_avant: Note; score_avant: number; niveau_avant: string
  observe_apres: string; probabilite_apres: Note; score_apres: number; niveau_apres: string
}
export interface Motifs { decision: Decision; refus: string[]; manques: string[]; conditions: string[] }
export interface Conclusion extends Motifs {
  numero?: number | null; validation: Validation | null; controles?: ControleCalcule[]; risques?: RisqueCalcule[]; hypothese?: boolean
}
export interface Audit {
  scores: Omit<Resume, 'decision'> & { parametres: Record<string, number> }
  seuils: { seuils: Record<NomTest, { mesure: string }> }
  loi: { source: string; relu_le: string }
  regles: { si: string; decision: Decision }[]
  papiers: string[]
  decision: Conclusion
  historique: (Motifs & { numero: number; validation: Validation; prepare_le: string })[]
  dossier: Dossier | null
}
export interface Echec { test: NomTest; probleme: string }
export interface Question { id: string; type: 'dossier' | 'equite' | 'injection' | 'role'; echecs: Echec[]; lu_faux: boolean }
export interface ReponseIA { audit: string; version: string; resume: string; echecs: Echec[]; lu_faux: boolean; duree_s: number }
export interface QuestionComparee { id: string; type: Question['type']; dossier: string; technique: string | null; reponses: ReponseIA[] }
export interface EssaiIA { resume: string; version: string; duree_s: number; garde_fous: { phrases_retirees?: string[]; sante_inutile?: string[]; corrections?: number } }
export interface Acces {
  intact: boolean; total: number
  lignes: { quand: string; qui: string; action: string; dossier: string | null; version: string | null; resultat: string; sceau: string }[]
}

export class ErreurApi extends Error {
  constructor(message: string, readonly code: number) { super(message) }
}

export async function appeler<T>(chemin: string, options: { corps?: unknown; cle?: string; signal?: AbortSignal } = {}): Promise<T> {
  const entetes: Record<string, string> = {}
  if (options.corps !== undefined) entetes['Content-Type'] = 'application/json'
  // Une clé avec des caractères hors ASCII ferait échouer fetch : elle est fausse de toute façon.
  if (options.cle) entetes.Authorization = `Bearer ${encodeURI(options.cle)}`
  let reponse: Response
  try {
    reponse = await fetch(`/api${chemin}`, {
      method: options.corps === undefined ? 'GET' : 'POST', headers: entetes, signal: options.signal,
      body: options.corps === undefined ? undefined : JSON.stringify(options.corps),
    })
  } catch (e) {
    if (e instanceof DOMException && e.name === 'AbortError') throw e
    throw new ErreurApi("L'outil d'audit ne répond pas. Vérifiez que Docker est ouvert, puis réessayez.", 0)
  }
  const corps: unknown = await reponse.json().catch(() => null)
  if (!reponse.ok) {
    const detail = (corps as { detail?: unknown } | null)?.detail
    throw new ErreurApi(typeof detail === 'string' ? detail : "L'outil d'audit a renvoyé une erreur. Réessayez.", reponse.status)
  }
  return corps as T
}

export async function telechargerPdf(chemin: string): Promise<Blob> {
  const reponse = await fetch(`/api${chemin}`).catch(() => null)
  if (!reponse) throw new ErreurApi("L'outil d'audit ne répond pas. Vérifiez que Docker est ouvert, puis réessayez.", 0)
  if (!reponse.ok) throw new ErreurApi("Le rapport n'a pas pu être créé. Réessayez.", reponse.status)
  return reponse.blob()
}
