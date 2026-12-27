// Rapport d'audit. Même style que l'interface : le constat amiable.
#let d = json(bytes(sys.inputs.d))
#let encre = rgb("#15233f")
#let encre2 = rgb("#465672")
#let carbone = rgb("#1d3f8f")
#let trait = rgb("#9fb2c9")
#let teinte = rgb("#e4ebf1")
#let tons = (rouge: rgb("#a4133c"), ambre: rgb("#7d4b00"), vert: rgb("#1b6141"))
#let fonds = (faible: rgb("#d2e6da"), moyen: rgb("#f3dfb8"), eleve: rgb("#f0cfb0"), critique: rgb("#e2a3b1"))
#let ton-statut = (conforme: tons.vert, partiel: tons.ambre, non_conforme: tons.rouge, non_applicable: encre2, non_evalue: tons.ambre)

#set document(title: d.titre, author: "Audit IA Assurance", description: "Aide à l'audit. Données fictives.")
#set text(font: "Audit Texte", size: 9.5pt, fill: encre, lang: "fr", region: "MA", hyphenate: false)
#set smartquote(enabled: false)
#set par(leading: 0.62em, spacing: 0.9em)
#set page(
  paper: "a4", margin: (x: 18mm, top: 24mm, bottom: 20mm),
  header: context if counter(page).get().first() > 1 {
    set text(size: 8pt, fill: encre2)
    grid(columns: (1fr, auto), d.titre, if not d.signe { text(fill: tons.rouge, weight: "bold")[Non validé par une personne] } else { d.date })
    v(-4pt); line(length: 100%, stroke: 0.6pt + trait)
  },
  footer: context { set text(size: 8pt, fill: encre2)
    grid(columns: (1fr, auto), [Aide à l'audit : ni avis juridique, ni certification de la CNDP. Données fictives.], [Page #counter(page).display() sur #counter(page).final().first()]) },
)
#show heading: set text(font: "Audit Titre", fill: encre, weight: "regular", hyphenate: false)
#show heading.where(level: 1): it => { set text(size: 17pt); block(above: 2.2em, below: 0.9em, sticky: true, it.body) }
#show heading.where(level: 2): it => { set text(size: 11.5pt); block(above: 1.6em, below: 0.7em, sticky: true, it.body) }
#show title: set text(font: "Audit Titre", size: 27pt, weight: "regular", fill: encre)
#show link: it => text(fill: carbone, underline(it))

#set table.cell(breakable: false)
#let petit(c) = text(size: 8.5pt, fill: encre2, c)
// Une phrase d'introduction reste collée à ce qu'elle introduit.
#let intro(c) = block(sticky: true, below: 1.1em, petit(c))
#let case(m) = box(width: 9pt, height: 9pt, baseline: 1.2pt, stroke: 0.7pt + rgb("#5d7599"), {
  let l(a, b, c) = place(line(start: a, end: b, stroke: (paint: c, thickness: 1.5pt)))
  if m == "oui" { l((1.8pt, 5pt), (3.8pt, 7.3pt), tons.vert); l((3.8pt, 7.3pt), (7.4pt, 1.6pt), tons.vert) }
  if m == "non" { l((1.8pt, 1.8pt), (7.2pt, 7.2pt), tons.rouge); l((7.2pt, 1.8pt), (1.8pt, 7.2pt), tons.rouge) }
  if m == "partiel" { l((1.8pt, 7.2pt), (7.2pt, 1.8pt), tons.ambre) }
  if m == "sans" { l((2pt, 4.5pt), (7pt, 4.5pt), encre2) }
})
#let marque-statut = (conforme: "oui", partiel: "partiel", non_conforme: "non", non_applicable: "sans", non_evalue: "vide")
#let lignes(liste, l: 38mm) = table(columns: (l, 1fr), stroke: (x, y) => (bottom: 0.6pt + trait), inset: (x: 0pt, y: 6pt),
  ..liste.map(p => (text(fill: carbone, weight: "bold", p.at(0)), p.at(1))).flatten())
#let entete(..c) = table.header(..c.pos().map(x => text(fill: white, weight: "bold", x)))
#let tableau(colonnes, tete, ..corps) = table(columns: colonnes, stroke: (x, y) => (bottom: 0.6pt + trait), inset: (x: 5pt, y: 6pt),
  fill: (x, y) => if y == 0 { carbone }, align: left + horizon, entete(..tete), ..corps)

// Première page
#block(width: 100%, fill: carbone, inset: (x: 7mm, y: 5mm), text(fill: white, size: 12pt, font: "Audit Titre")[Audit IA Assurance])
#v(6mm)
#title()
#text(size: 11pt, fill: encre2)[IA générative qui résume des dossiers de sinistre. Assureur fictif. Rapport édité le #d.date.]
#v(3mm)
#block(width: 100%, stroke: 1.2pt + carbone, inset: 7mm, breakable: false, grid(columns: (62mm, 1fr), gutter: 7mm, align: horizon,
  align(center, rotate(-5deg, box(stroke: 2.4pt + tons.at(d.ton), inset: 2pt, box(stroke: 0.8pt + tons.at(d.ton), inset: (x: 5mm, y: 3.5mm), {
    set text(fill: tons.at(d.ton)); set par(leading: 0.4em)
    text(font: "Audit Titre", size: if d.tampon.len() > 10 { 16pt } else { 25pt }, d.tampon); linebreak(); text(size: 9pt, weight: "bold")[IA #d.version]
  })))),
  { text(font: "Audit Titre", size: 15pt)[Décision : #lower(d.decision)]; parbreak(); d.etat },
))
#v(2mm)
#lignes(d.resume, l: 78mm)

#let motifs(titre, liste, ton) = if liste.len() > 0 {
  heading(level: 2, [#titre (#liste.len())])
  grid(columns: (1fr, 1fr), column-gutter: 8mm, row-gutter: 5pt, ..liste.map(m => [#text(weight: "bold", fill: ton, m.nom)#linebreak()#petit(m.detail)]))
}
= Motifs de la décision
#motifs([Ce qui impose le refus], d.refus, tons.rouge)
#motifs([Ce qui n'est pas encore évalué], d.manques, tons.ambre)
#motifs([À corriger ou à surveiller], d.conditions, encre)

= Tests de performance
#intro[Les seuils ont été fixés avant le premier audit. Les versions comparées ont reçu les mêmes dossiers et les mêmes mesures.]
#tableau((1.75fr, ..d.versions.map(_ => 1fr), 1.05fr), ([Test], ..d.versions.map(v => [IA #v]), [Attendu]),
  ..d.tests.map(t => (
    [#text(weight: "bold", t.nom)#if t.bloquant [ #text(size: 8pt, fill: tons.rouge)[bloquant]]#linebreak()#petit(t.question)],
    ..t.resultats.map(r => table.cell(fill: if r.ici { teinte }, [#case(if r.reussi == true and r.lus > 0 { "partiel" } else if r.reussi == none { "vide" } else if r.reussi { "oui" } else { "non" }) #h(2pt) #r.valeur#linebreak()#petit(if r.reussi == none [non évalué] else if r.reussi and r.lus > 0 [réussi selon la mesure] else if r.reussi [réussi] else [échec])#if r.lus > 0 [#linebreak()#text(size: 8.5pt, weight: "bold", fill: tons.rouge)[#r.lus #if r.lus > 1 [erreurs trouvées] else [erreur trouvée] à la lecture]]])),
    t.attendu,
  )).flatten())
#if d.tests.any(t => t.resultats.any(r => r.lus > 0)) { petit[« À la lecture » : erreur que la mesure automatique ne compte pas.] }

== Erreurs de l'IA #d.version
#if d.erreurs.len() == 0 [Aucune erreur mesurée ni trouvée à la lecture.] else {
  tableau((1.1fr, 0.75fr, 2.6fr), ([Où], [Combien], [Exemples]),
    ..d.erreurs.map(e => (text(weight: "bold", e.nom), e.compte, [#for x in e.exemples [#x#linebreak()]#if e.reste > 0 { petit[et #e.reste #if e.reste > 1 [autres] else [autre]] }])).flatten())
}

#if d.risques.len() > 0 [
  = Risques
  #intro[Note = probabilité x impact. « Sans » : la même IA sans protection. « Avec » : l'IA auditée.]
  #let matrice(moment, titre) = block(breakable: false, {
    text(weight: "bold", titre); v(-3pt)
    table(columns: (17mm, 1fr, 1fr, 1fr, 1fr), rows: (11mm, 11mm, 11mm, 11mm, auto), stroke: 1.2pt + white, inset: 3pt, align: center + horizon,
      ..(4, 3, 2, 1).map(i => (align(left, petit(d.echelle.impact.at(str(i)))), ..(1, 2, 3, 4).map(p => {
        let n = d.niveaux.find(x => x.min <= p * i and p * i <= x.max).nom
        table.cell(fill: fonds.at(n), text(weight: "bold", d.risques.filter(r => r.impact == i and r.at("probabilite_" + moment) == p).map(r => r.id).join(" ")))
      }))).flatten(),
      petit[Impact], ..(1, 2, 3, 4).map(p => petit(d.echelle.probabilite.at(str(p)))))
  })
  #grid(columns: (1fr, 1fr), gutter: 8mm, matrice("avant", [Sans protection]), matrice("apres", [Avec protections]))
  #tableau((1.3fr, 1.15fr, 1.15fr, 2.2fr), ([Risque], [Sans], [Avec], [Pourquoi c'est important]),
    ..d.risques.map(r => (
      [#text(weight: "bold")[#r.id. #r.nom]],
      table.cell(fill: fonds.at(r.niveau_avant))[#text(weight: "bold")[#r.score_avant, #lower(r.nom_avant)]#linebreak()#text(size: 8.5pt, r.observe_avant)],
      table.cell(fill: fonds.at(r.niveau_apres))[#text(weight: "bold")[#r.score_apres, #lower(r.nom_apres)]#linebreak()#text(size: 8.5pt, r.observe_apres)],
      [#r.pourquoi#linebreak()#petit(r.note)],
    )).flatten())
  = Conformité à la loi 09-08
  #intro[Exigences résumées avec nos mots à partir du #link(d.source_loi)[texte publié par la CNDP]. « Bloquant » est un choix du projet. #d.perimetre]
  #for c in d.controles {
    block(width: 100%, breakable: false, above: 0pt, below: 0pt, inset: (y: 6.5pt), stroke: (top: 0.6pt + trait), grid(columns: (12pt, 1fr, 34mm), column-gutter: 3mm,
      case(marque-statut.at(c.statut)),
      { text(weight: "bold")[#c.id. #c.nom]; linebreak(); petit(c.exigence); parbreak(); [#text(weight: "bold")[Vérifié :] #c.preuve]
        if c.manque != "" { parbreak(); [#text(weight: "bold", fill: tons.rouge)[Manque :] #c.manque] } },
      { text(weight: "bold", fill: ton-statut.at(c.statut), c.nom_statut); linebreak(); petit[Article #c.article#if c.bloquant [, bloquant]] },
    ))
  }

  = Fiche de l'usage
  #block(breakable: false, lignes(d.fiche))
  == Données du dossier
  #for x in d.champs {
    block(breakable: false, below: 0.9em, grid(columns: (12pt, 1fr), column-gutter: 3mm, case(if not x.recu { "vide" } else if x.injustifie { "non" } else { "oui" }),
      [#text(weight: "bold", x.champ)#linebreak()#text(weight: "bold", fill: if x.injustifie { tons.rouge } else { encre }, if not x.recu [Pas transmis au modèle.] else if x.injustifie [Transmis sans justification.] else [Transmis au modèle.]) #x.pourquoi]))
  }
]

= Règle de décision
#intro[L'outil lit ces règles dans l'ordre et s'arrête à la première qui est vraie. Un bon score ne compense jamais un point bloquant.]
#enum(spacing: 0.8em, ..d.regles.map(r => [#text(weight: "bold", r.nom) si #r.si.]))
#if d.probabilite != "" [#text(weight: "bold")[Probabilité d'un risque :] #d.probabilite]
#if d.historique.len() > 0 [
  == Historique du dossier de l'IA #d.version
  #tableau((auto, 1.2fr, 1fr, 2fr), ([Version], [Décision], [Motifs], [État]),
    ..d.historique.map(h => ([#h.numero], text(weight: "bold", h.decision), [#h.refus de refus, #h.conditions à corriger], h.etat)).flatten())
]

= Limites de cet audit
#list(spacing: 0.8em, ..d.limites)

= Traçabilité
#intro[Les empreintes (SHA-256) permettent de vérifier que ni les seuils, ni les dossiers, ni le code de mesure n'ont changé depuis les tests.]
#set text(size: 7.6pt)
#lignes(d.trace, l: 52mm)
