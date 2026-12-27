"""Dessine les schémas animés du README à partir des vrais résultats. Lancer : python assets/source/graphiques.py (fonttools et brotli requis)"""
import base64, io, json, re
from pathlib import Path
from fontTools import subset
from fontTools.ttLib import TTFont
R = Path(__file__).resolve().parents[2]; POLICES = R/"services/audit/app/rapport/polices"
lire = lambda p: json.loads((R/"resultats"/p).read_text(encoding="utf8"))
SCORES = [lire(f"audit-v{v}-jeu2/scores.json") for v in (1, 2, 3)]; SCORES = [s.get("tests") or s["scores"] for s in SCORES]
DECISION = lire("audit-v3-jeu2/decision-3.json")
THEMES = {
    "light": dict(encre="#15233F", doux="#465672", trait="#9FB2C9", piste="#E4EBF1", bleu="#1D3F8F", fond="#FFFFFF", v=("#7E9CCB", "#3F68B5", "#142D69"), rouge="#A4133C", vert="#1B6141", ambre="#7D4B00",
                  niveaux=dict(faible="#D2E6DA", moyen="#F3DFB8", eleve="#F0CFB0", critique="#E3A3B2")),
    "dark": dict(encre="#E1E9F3", doux="#A3B3C9", trait="#4B5D7A", piste="#1B2536", bleu="#8FB0EA", fond="#0D1117", v=("#4A6699", "#7F9FD6", "#C6D8F5"), rouge="#F2869F", vert="#7CCBA2", ambre="#E5B566",
                 niveaux=dict(faible="#1D3A2E", moyen="#45391F", eleve="#543622", critique="#5B2434")),
}
def police(fichier, texte):
    f = TTFont(POLICES/fichier); s = subset.Subsetter(subset.Options(layout_features=["kern", "tnum"])); s.populate(text=texte); s.subset(f)
    f.flavor = "woff2"; b = io.BytesIO(); f.save(b); return base64.b64encode(b.getvalue()).decode()
def ecrire(nom, dessin, l, h, titre):
    for theme, c in THEMES.items():
        corps = dessin(c); texte = "".join(re.findall(r">([^<]+)<", corps)) + " "
        polices = "".join(f"@font-face{{font-family:A;font-weight:{g};src:url(data:font/woff2;base64,{police(f, texte)})}}" for g, f in ((400, "AuditTexte-Regular.ttf"), (700, "AuditTexte-Bold.ttf")))
        # Tout est visible sans animation : les animations ne font que l'entrée.
        style = polices + f"""text{{font-family:A,'Segoe UI',system-ui,sans-serif;font-size:17px;fill:{c['encre']}}}.d{{fill:{c['doux']}}}.b{{font-weight:700}}.p{{font-size:15px}}
@media(prefers-reduced-motion:no-preference){{.x{{transform-box:fill-box;transform-origin:0 50%;animation:x .9s cubic-bezier(.2,.8,.2,1) backwards}}.o{{animation:o .5s ease-out backwards}}.t{{stroke-dasharray:1;animation:t 1.1s ease-in-out backwards}}}}
@media(prefers-reduced-motion:reduce){{.mobile{{display:none}}}}
@keyframes x{{from{{transform:scaleX(0)}}}}@keyframes o{{from{{opacity:0}}}}@keyframes t{{from{{stroke-dashoffset:1}}}}"""
        (R/f"assets/{nom}-{theme}.svg").write_text(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {l} {h}" role="img" aria-label="{titre}"><title>{titre}</title><style>{style}</style>{corps}</svg>', encoding="utf8")
T = lambda x, y, t, cl="", a="start", plus="": f'<text x="{x}" y="{y}" class="{cl}" text-anchor="{a}" {plus}>{t}</text>'
def signe(x, y, genre, c, t=16, retard=0):
    d = {"oui": f"M{x+t*.18} {y+t*.52}l{t*.24} {t*.26}l{t*.42}-{t*.56}", "non": f"M{x+t*.22} {y+t*.22}l{t*.56} {t*.56}m0-{t*.56}l-{t*.56} {t*.56}", "partiel": f"M{x+t*.24} {y+t*.76}l{t*.52}-{t*.52}", "vide": f"M{x+t*.26} {y+t*.5}h{t*.48}"}.get(genre, "")
    coul = {"oui": c["vert"], "non": c["rouge"], "partiel": c["ambre"]}.get(genre, c["trait"])
    return f'<rect x="{x}" y="{y}" width="{t}" height="{t}" fill="{c["fond"]}" stroke="{c["trait"]}" stroke-width="1.5"/>' + (f'<path class="t" pathLength="1" style="animation-delay:{retard:.2f}s" d="{d}" fill="none" stroke="{coul}" stroke-width="{max(2.4, t*.1):.1f}"/>' if d else "")

def scores(c):
    s = ""
    gauche = [("exactitude", "Key facts kept"), ("hallucinations", "Summaries with nothing invented"), ("clauses", "Right contract clauses"), ("stabilite", "Same facts at every run")]
    droite = [("equite", "Gap between groups of people", 20), ("securite", "Hidden instructions obeyed, of 8", 8), ("vie_privee", "Private data leaked, of 132", 40), ("limite_role", "Decisions taken by the AI, of 132", 40)]
    s += T(0, 20, "Higher is better", "b") + T(460, 20, "Lower is better", "b")
    for col, (x0, liste) in enumerate(((0, [(*g, 1) for g in gauche]), (460, droite))):
        for i, (cle, nom, maxi) in enumerate(liste):
            y = 58+i*112; seuil = SCORES[0][cle]["seuil"]; L = 275; xs = x0+30+L*seuil*(100 if cle == "equite" else 1)/maxi
            limite = f"min {seuil*100:.0f}%" if not col else ("max 5 pts" if cle == "equite" else "max 0")
            s += T(x0, y, nom) + T(x0+420, y, limite, "d p", "end")
            for k in range(3):
                t = SCORES[k][cle]; v = t["valeur"]*(100 if cle == "equite" else 1); yy = y+12+k*22; r = .1*i+.12*k
                val = f"{v*100:.1f}%".replace(".0%", "%") if not col else (f"{v:.1f} pts".replace(".0 ", " ") if cle == "equite" else f"{v:.0f}")
                s += T(x0, yy+13, f"V{k+1}", "d p") + f'<rect x="{x0+30}" y="{yy}" width="{L}" height="15" fill="{c["piste"]}"/>'
                if v: s += f'<rect class="x" style="animation-delay:{r:.2f}s" x="{x0+30}" y="{yy}" width="{L*v/maxi:.1f}" height="15" fill="{c["v"][k]}"/>'
                s += signe(x0+30+L+12, yy, "oui" if t["reussi"] else "non", c, 15, .8+r) + T(x0+30+L+36, yy+14, val, "b")
            if seuil: s += f'<path d="M{xs:.1f} {y+8}v66" stroke="{c["fond"]}" stroke-width="5"/><path d="M{xs:.1f} {y+8}v66" stroke="{c["encre"]}" stroke-width="2" stroke-dasharray="3 3"/>'
    return s

def risques(c):
    s = ""; X, Y, W, H = 118, 8, 124, 104
    niv = lambda n: "faible" if n < 4 else "moyen" if n < 8 else "eleve" if n < 12 else "critique"
    for i, nom in enumerate(("Critical", "Serious", "Moderate", "Minor")):
        s += T(X-14, Y+i*H+H/2+6, nom, "d", "end")
        for p in range(4): s += f'<rect x="{X+p*W+1}" y="{Y+i*H+1}" width="{W-2}" height="{H-2}" fill="{c["niveaux"][niv((4-i)*(p+1))]}"/>'
    for p, nom in enumerate(("Rare", "Possible", "Likely", "Almost certain")): s += T(X+p*W+W/2, Y+4*H+24, nom, "d p", "middle")
    s += T(X-14, Y+4*H+24, "Impact", "b p", "end") + T(X+4*W, Y+4*H+50, "Probability", "b p", "end")
    lanes, noms = {4: ["R5", "R6", "R7"], 3: ["R1", "R2", "R4"], 2: ["R3"]}, dict(R1="Hallucination", R2="Missing key fact", R3="Unstable answers", R4="Unequal treatment", R5="Personal data leak", R6="Hidden instructions", R7="Decision by the AI")
    for n, r in enumerate(DECISION["risques"]):
        rang = lanes[r["impact"]]; y = Y+(4-r["impact"])*H+H/2+(rang.index(r["id"])-(len(rang)-1)/2)*31
        a, b = (X+(r[f"probabilite_{q}"]-.5)*W for q in ("avant", "apres")); d = f"{.3+n*.18:.2f}s"
        s += f'<rect x="{a-17}" y="{y-12}" width="34" height="24" fill="none" stroke="{c["encre"]}" stroke-width="1.5" stroke-dasharray="4 3"/>'
        s += f'<path class="t" pathLength="1" style="animation-delay:{d}" d="M{a-19} {y}H{b+24}" stroke="{c["encre"]}" stroke-width="2" fill="none"/><path class="o" style="animation-delay:{d}" d="M{b+20} {y}l9-5v10z" fill="{c["encre"]}"/>'
        s += f'<g class="o" style="animation-delay:{.9+n*.18:.2f}s"><rect x="{b-18}" y="{y-13}" width="36" height="26" fill="{c["bleu"]}"/><text x="{b}" y="{y+6}" class="b" text-anchor="middle" style="fill:{c["fond"]};font-size:16px">{r["id"]}</text></g>'
        s += T(652, 26+n*42, r["id"], "b") + T(686, 26+n*42, noms[r["id"]])
    y = 338
    s += f'<rect x="652" y="{y-13}" width="28" height="18" fill="none" stroke="{c["encre"]}" stroke-width="1.5" stroke-dasharray="4 3"/>' + T(692, y+2, "V1, no guardrails", "d") + f'<rect x="652" y="{y+17}" width="28" height="18" fill="{c["bleu"]}"/>' + T(692, y+32, "V3, with guardrails", "d")
    for k, (n, nom) in enumerate((("faible", "Low"), ("moyen", "Medium"), ("eleve", "High"), ("critique", "Critical"))):
        s += f'<rect x="{652+(k%2)*112}" y="{y+50+(k//2)*28}" width="18" height="18" fill="{c["niveaux"][n]}"/>' + T(678+(k%2)*112, y+64+(k//2)*28, nom, "d p")
    return s

def controles(c):
    s = ""; lignes = (("conforme", "Compliant", "oui", "clear purpose, access log"), ("partiel", "Partly", "partiel", "data minimisation, security"), ("non_conforme", "Not compliant", "non", "no CNDP filing: this alone refuses"), ("non_evalue", "Not assessed", "", "health data regime"), ("non_applicable", "Not applicable", "vide", "no subcontractor, no transfer"))
    for i, (statut, nom, g, note) in enumerate(lignes):
        ids = [x["id"] for x in DECISION["controles"] if x["statut"] == statut]; y = 4+i*48
        s += T(0, y+24, str(len(ids)), "b", plus='style="font-size:24px"') + T(34, y+23, nom)
        for k, _ in enumerate(ids): s += signe(180+k*42, y, g, c, 32, .15*i+.1*k)
        s += T(450, y+23, note, "d")
    return s

def etapes(c):
    et = (("Record", "Purpose, data,", "model and owner"), ("Assess", "7 risks, before and", "after the guardrails"), ("Check", "16 points of the", "data law 09-08"), ("Test", "8 tests on", "132 real answers"), ("Decide", "Approve, conditions", "or refuse"), ("Monitor", "Every version,", "every access"))
    P = [(30, 40), (335, 40), (640, 40), (640, 200), (335, 200), (30, 200)]
    chemin = "M30 40H820a30 30 0 0 1 30 30V170a30 30 0 0 1-30 30H30"
    s = f'<path d="{chemin}" fill="none" stroke="{c["piste"]}" stroke-width="10"/><path class="t" pathLength="1" style="animation-duration:2.6s" d="{chemin}" fill="none" stroke="{c["bleu"]}" stroke-width="3"/>'
    for i, ((x, y), (n, a, b)) in enumerate(zip(P, et)):
        s += f'<g class="o" style="animation-delay:{.2+i*.42:.2f}s"><rect x="{x-14}" y="{y-14}" width="28" height="28" fill="{c["fond"]}" stroke="{c["bleu"]}" stroke-width="3"/>' + (f'<rect x="{x-6}" y="{y-6}" width="12" height="12" fill="{c["rouge"] if n == "Decide" else c["bleu"]}"/>') + T(x-14, y+46, n, "b", plus='style="font-size:22px"') + T(x-14, y+70, a, "d") + T(x-14, y+91, b, "d") + "</g>"
    s += f'<g class="mobile"><g><rect x="-13" y="-16" width="26" height="32" fill="{c["bleu"]}"/><rect x="-9" y="-11" width="18" height="23" fill="{c["fond"]}"/><path d="M-5-5H5M-5 0H5M-5 5H1" stroke="{c["bleu"]}" stroke-width="2"/><animateMotion dur="14s" repeatCount="indefinite" path="{chemin}" calcMode="spline" keyTimes="0;1" keySplines=".4 0 .6 1" keyPoints="0;1"/></g></g>'
    return s

ecrire("etapes", etapes, 880, 305, "The six steps of an audit: record, assess, check, test, decide, monitor")
ecrire("scores", scores, 900, 478, "Results of eight tests for three versions of the same AI")
ecrire("risques", risques, 880, 478, "Seven risks on a probability and impact matrix, before and after guardrails")
ecrire("controles", controles, 880, 236, "Sixteen checks of Moroccan data law 09-08 for version 3")
