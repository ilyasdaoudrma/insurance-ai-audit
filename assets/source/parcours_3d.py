"""Rend le parcours 3D du README. Lancer : blender -b -P parcours_3d.py -- assets/source/objets-3d <dossier de sortie> [image1,image2]"""
import bpy, sys, math
from mathutils import Vector
GLB, SORTIE = sys.argv[sys.argv.index("--")+1:][:2]
SEULES = [int(i) for i in sys.argv[-1].split(",")] if sys.argv[-1].replace(",", "").isdigit() else None
IPS, DEBUT, FIN = 20, 1, 190
bpy.ops.wm.read_factory_settings(use_empty=True)
S = bpy.context.scene
lin = lambda h: [((c/12.92) if c <= .04045 else ((c+.055)/1.055)**2.4) for c in (int(h[i:i+2], 16)/255 for i in (0, 2, 4))]+[1]
def mat(nom, h, rug=.6):
    m = bpy.data.materials.new(nom); m.use_nodes = True; b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = lin(h); b.inputs["Roughness"].default_value = rug; return m
SOL, ENCRE, BLEU, ROUGE, TRAIT = mat("sol", "DCE5ED", .9), mat("encre", "15233F"), mat("ligne", "1D3F8F"), mat("tampon-encre", "A4133C"), mat("trait-sol", "9FB2C9")
def vide(nom, p=(0, 0, 0), parent=None):
    o = bpy.data.objects.new(nom, None); o.location = p; S.collection.objects.link(o); o.parent = parent; return o
def objet(nom, p, echelle=1, rot=(0, 0, 0)):
    avant = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=f"{GLB}/{nom}.glb"); neufs = [o for o in bpy.data.objects if o not in avant]
    r = vide(nom)
    for o in neufs:
        if o.parent is None: o.parent = r
    bpy.context.view_layer.update(); r.location = p; r.scale = (echelle,)*3; r.rotation_euler = rot
    return r, [o for o in neufs if o.type == "MESH"]
def sous(pivot, enfants, parent):
    e = vide("pivot", pivot, parent)
    for o in enfants:
        m = o.matrix_local.copy(); o.parent = e; o.matrix_parent_inverse.identity(); o.matrix_local = m; o.location -= Vector(pivot)
    return e
def cle(o, champ, valeurs, i=None):
    for f, v in valeurs:
        if i is None: setattr(o, champ, v); o.keyframe_insert(champ, frame=f)
        else: getattr(o, champ)[i] = v; o.keyframe_insert(champ, index=i, frame=f)
def plan(x, y, z, l, p, h, m):
    bpy.ops.mesh.primitive_cube_add(size=1, location=(x, y, z)); o = bpy.context.object; o.scale = (l, p, h); o.data.materials.append(m); return o
def texte(t, x, y, z, taille, m, parent=None, align="CENTER"):
    c = bpy.data.curves.new(t, "FONT"); c.body = t; c.size = taille; c.align_x = align; c.align_y = "CENTER"; c.extrude = .004; c.offset = .008 if parent else 0
    c.font = bpy.data.fonts.load("C:/Windows/Fonts/bahnschrift.ttf", check_existing=True); c.materials.append(m)
    o = bpy.data.objects.new(t, c); o.location = (x, y, z); S.collection.objects.link(o); o.parent = parent; return o

plan(10, 0, -.06, 120, 60, .1, SOL)
PAS, YF = 5.2, -1.15
X = [0, PAS, 2*PAS, 3*PAS, 4*PAS]
plan(X[4]/2, YF, -.004, X[4], .07, .012, BLEU)
for x in X: plan(x, YF, -.002, .34, .34, .014, BLEU)
for x, t in zip(X, ("Claim file", "Ethics", "Compliance", "Performance", "Decision")): texte(t, x, YF-1.72, 0, .46, ENCRE)

# Le dossier voyage à plat, avec une pause à chaque station
bal, mb = objet("balance", (X[1], 1.35, 1.12), 1.05, (0, 0, math.radians(8)))
cad, mc = objet("cadenas", (X[2], 1.35, 1.1), 1.0, (0, 0, math.radians(14)))
jau, mj = objet("jauge", (X[3], 1.35, .36), 1.25, (0, 0, math.radians(-8)))
dos, md = objet("dossier", (0, YF, .17), .92, (math.radians(-90), 0, 0))
tam, mt = objet("tampon", (X[4]+.1, YF-.1, 4), .62)
A = [(1, 0), (12, 0), (34, 1), (46, 1), (68, 2), (80, 2), (102, 3), (114, 3), (136, 4), (FIN, 4)]
cle(dos, "location", [(f, X[k]) for f, k in A], 0)
cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); S.collection.objects.link(cam); S.camera = cam; cam.data.lens = 47
cam.location = (0, -13.2, 9.2); cam.rotation_euler = (Vector((0, -.45, .62))-cam.location).to_track_quat("-Z", "Y").to_euler()
cle(cam, "location", [(f, X[k]+(.0 if k else .6)) for f, k in A], 0)
# Balance : le fléau oscille puis se remet à niveau
fleau = sous((0, 0, .78), [o for o in mb if abs(o.matrix_local.translation.x) > .3 or (abs(o.matrix_local.translation.z-.78) < .02 and max(o.dimensions) > 1.5)], bal)
cle(fleau, "rotation_euler", [(28, math.radians(9)), (36, math.radians(-8)), (43, math.radians(5)), (50, math.radians(-2.5)), (57, 0)], 1)
# Cadenas : l'anse se ferme
anse = sous((0, 0, 0), [o for o in mc if o.name.startswith("anse")], cad)
cle(anse, "location", [(66, .34), (76, 0)], 2)
# Jauge : l'aiguille monte
aig = [o for o in mj if o.name.startswith("Cylinder")]; aig = [min(aig, key=lambda o: min(o.dimensions))]
aiguille = sous((0, 0, 0), aig, jau)
cle(aiguille, "rotation_euler", [(98, math.radians(-118)), (110, math.radians(12)), (117, math.radians(-5)), (123, 0)], 1)
for o, f in ((bal, 30), (cad, 64), (jau, 98)):
    z = o.rotation_euler.z; cle(o, "rotation_euler", [(f-14, z-math.radians(38)), (f+12, z)], 2)
# Tampon : il tombe, marque, remonte
cle(tam, "location", [(1, 9), (128, 9), (144, 1.75), (150, 2.0), (155, .86), (159, .86), (170, 2.15), (FIN, 2.15)], 2)
cle(tam, "location", [(159, X[4]+.1), (172, X[4]+1.75)], 0); cle(tam, "rotation_euler", [(159, 0), (172, math.radians(16))], 1)
marque = vide("marque", (X[4]+.1, YF-.1, .232)); marque.rotation_euler.z = math.radians(9)
for l, p, e in ((1.24, .56, .032), (1.13, .45, .012)):
    for sx, sy, a, b in ((0, p/2, l+e, e), (0, -p/2, l+e, e), (l/2, 0, e, p), (-l/2, 0, e, p)):
        o = plan(sx, sy, 0, a, b, .006, ROUGE); o.parent = marque
texte("Refusé", 0, .0, 0, .33, ROUGE, marque)
for o in marque.children:
    for f, c in ((1, True), (155, False)): o.hide_render = c; o.visible_shadow = False; o.keyframe_insert("hide_render", frame=f)

w = bpy.data.worlds.new("w"); w.use_nodes = True; w.node_tree.nodes["Background"].inputs[0].default_value = lin("DDE7F0"); w.node_tree.nodes["Background"].inputs[1].default_value = .62; S.world = w
l = bpy.data.objects.new("soleil", bpy.data.lights.new("soleil", "SUN")); l.data.energy = 2.25; l.data.angle = .12; l.rotation_euler = (math.radians(42), math.radians(-28), 0); S.collection.objects.link(l)
S.render.engine = "CYCLES"; S.cycles.samples = 24; S.cycles.denoiser = "OPTIX"; S.cycles.use_denoising = True; S.cycles.max_bounces = 4
p = bpy.context.preferences.addons["cycles"].preferences
for t in ("OPTIX", "CUDA"):
    try: p.compute_device_type = t; p.get_devices(); [setattr(d, "use", True) for d in p.devices]; S.cycles.device = "GPU"; break
    except Exception as e: print(t, e)
S.view_settings.view_transform = "Standard"; S.render.resolution_x, S.render.resolution_y = 1200, 560; S.render.fps = IPS; S.render.use_persistent_data = True
S.frame_start, S.frame_end = DEBUT, FIN; S.render.filepath = f"{SORTIE}/"
if SEULES:
    for f in SEULES: S.frame_set(f); S.render.filepath = f"{SORTIE}/{f:04d}.png"; bpy.ops.render.render(write_still=True)
else: bpy.ops.render.render(animation=True)
