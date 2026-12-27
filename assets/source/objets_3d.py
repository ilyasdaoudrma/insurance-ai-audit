"""Crée les cinq objets 3D (.glb). Lancer : blender -b -P objets_3d.py -- <dossier de sortie>"""
import bpy, sys, math
from mathutils import Vector
SORTIE = sys.argv[-1]
def lin(h):
    return [((c/12.92) if c <= .04045 else ((c+.055)/1.055)**2.4) for c in (int(h[i:i+2], 16)/255 for i in (0, 2, 4))] + [1]
def mat(nom, h, rug=.45, metal=0):
    m = bpy.data.materials.new(nom); m.use_nodes = True; b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = lin(h); b.inputs["Roughness"].default_value = rug; b.inputs["Metallic"].default_value = metal
    return m
def vide():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    return dict(bleu=mat("bleu", "1D3F8F"), nuit=mat("nuit", "142D69"), papier=mat("papier", "F8FAFB", .8), teinte=mat("teinte", "C3D2E2", .8),
                trait=mat("trait", "8FA5C0", .8), rouge=mat("rouge", "A4133C", .5), vert=mat("vert", "2B7D55", .5), ambre=mat("ambre", "D9972F", .5), acier=mat("acier", "7489A3", .4, .3))
def fini(o, m, bord=0, seg=4):
    o.data.materials.clear(); o.data.materials.append(m)
    if bord:
        b = o.modifiers.new("b", "BEVEL"); b.width = bord; b.segments = seg; b.limit_method = "ANGLE"
    for p in o.data.polygons: p.use_smooth = True
    n = o.modifiers.new("n", "WEIGHTED_NORMAL"); n.keep_sharp = True
    return o
def boite(x, y, z, l, p, h, m, bord=.01, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_cube_add(size=1, location=(x, y, z), rotation=rot); o = bpy.context.object; o.scale = (l, p, h)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True); return fini(o, m, bord)
def cyl(a, b, r, m, bord=0, cotes=48):
    a, b = Vector(a), Vector(b); d = b-a
    bpy.ops.mesh.primitive_cylinder_add(vertices=cotes, radius=r, depth=d.length, location=(a+b)/2); o = bpy.context.object
    o.rotation_euler = d.to_track_quat("Z", "Y").to_euler(); return fini(o, m, bord)
def tour(profil, m, pas=64):
    """Solide de révolution autour de z, profil = [(rayon, z)], lissé quand il a plus de huit points."""
    if len(profil) > 8:
        q = [profil[0], *profil[:11], profil[10]]; doux = []
        for i in range(1, len(q)-2):
            for k in range(6):
                t = k/6; doux.append(tuple(max(0, .5*(2*q[i][c]+(q[i+1][c]-q[i-1][c])*t+(2*q[i-1][c]-5*q[i][c]+4*q[i+1][c]-q[i+2][c])*t*t+(3*q[i][c]-q[i-1][c]-3*q[i+1][c]+q[i+2][c])*t**3)) if c == 0 else .5*(2*q[i][c]+(q[i+1][c]-q[i-1][c])*t+(2*q[i-1][c]-5*q[i][c]+4*q[i+1][c]-q[i+2][c])*t*t+(3*q[i][c]-q[i-1][c]-3*q[i+1][c]+q[i+2][c])*t**3) for c in (0, 1)))
        profil = doux+profil[10:]
    v = [(r*math.cos(2*math.pi*i/pas), r*math.sin(2*math.pi*i/pas), z) for r, z in profil for i in range(pas)]
    f = [(j*pas+i, j*pas+(i+1) % pas, (j+1)*pas+(i+1) % pas, (j+1)*pas+i) for j in range(len(profil)-1) for i in range(pas)]
    me = bpy.data.meshes.new("tour"); me.from_pydata(v, [], f); me.update(); o = bpy.data.objects.new("tour", me); bpy.context.collection.objects.link(o)
    return fini(o, m)
def arc(rint, rext, a0, a1, prof, m, y=0, n=24):
    v = []
    for i in range(n+1):
        a = math.radians(a0+(a1-a0)*i/n)
        for r in (rint, rext):
            for yy in (y-prof/2, y+prof/2): v.append((r*math.cos(a), yy, r*math.sin(a)))
    f = []
    for i in range(n):
        k, l = 4*i, 4*i+4
        f += [(k, k+2, l+2, l), (k+1, l+1, l+3, k+3), (k, l, l+1, k+1), (k+2, k+3, l+3, l+2)]
    f += [(0, 1, 3, 2), (4*n, 4*n+2, 4*n+3, 4*n+1)]
    me = bpy.data.meshes.new("arc"); me.from_pydata(v, [], f); me.update(); o = bpy.data.objects.new("arc", me); bpy.context.collection.objects.link(o)
    bpy.context.view_layer.objects.active = o; bpy.ops.object.select_all(action="DESELECT"); o.select_set(True)
    bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.mesh.select_all(action="SELECT"); bpy.ops.mesh.normals_make_consistent(inside=False); bpy.ops.object.mode_set(mode="OBJECT")
    return fini(o, m, .012)
def sauver(nom):
    bpy.ops.export_scene.gltf(filepath=f"{SORTIE}/{nom}.glb", export_format="GLB", export_apply=True, export_yup=True)
    # aperçu de contrôle
    s = bpy.context.scene; s.render.engine = "CYCLES"; s.cycles.samples = 24; s.render.resolution_x = s.render.resolution_y = 420
    w = bpy.data.worlds.new("w"); w.use_nodes = True; w.node_tree.nodes["Background"].inputs[0].default_value = lin("E4EBF1"); s.world = w
    c = bpy.data.objects.new("c", bpy.data.cameras.new("c")); bpy.context.collection.objects.link(c); c.location = (3, -6, 2.4)
    c.rotation_euler = (Vector((0, 0, 0))-c.location).to_track_quat("-Z", "Y").to_euler(); s.camera = c; c.data.lens = 70
    l = bpy.data.objects.new("l", bpy.data.lights.new("l", "SUN")); l.data.energy = 2; l.rotation_euler = (.7, .3, .5); bpy.context.collection.objects.link(l)
    s.render.filepath = f"{SORTIE}/apercu-{nom}.png"; bpy.ops.render.render(write_still=True)

M = vide()  # dossier de sinistre : chemise, feuilles, constat
boite(0, .09, 0, 1.9, .05, 2.4, M["bleu"], .02); boite(-.5, .092, 1.27, .8, .04, .2, M["bleu"], .02)
boite(.05, .035, .02, 1.68, .02, 2.2, M["teinte"], .005, (0, math.radians(3), 0)); boite(-.02, .005, 0, 1.68, .02, 2.2, M["papier"], .005, (0, math.radians(-1.5), 0))
boite(0, -.025, 0, 1.68, .02, 2.2, M["papier"], .005); boite(0, -.045, .92, 1.68, .025, .34, M["nuit"], .004)
for z, l in ((.5, 1.05), (.3, .85), (.1, 1.0), (-.1, .7)):
    boite(-.62, -.045, z, .12, .025, .12, M["bleu"], .004); boite(-.44+l/2, -.042, z, l, .018, .055, M["trait"], .004)
boite(.32, -.042, -.62, .8, .018, .5, M["teinte"], .004); boite(-.45, -.042, -.5, .55, .018, .055, M["trait"], .004); boite(-.5, -.042, -.7, .45, .018, .055, M["trait"], .004)
sauver("dossier")

M = vide()  # tampon encreur
tour([(0, 1.25), (.16, 1.24), (.3, 1.17), (.38, 1.03), (.39, .9), (.34, .74), (.24, .58), (.17, .4), (.15, .2), (.16, 0), (.21, -.18), (.32, -.32), (.42, -.38), (.42, -.42), (0, -.42)], M["bleu"])
boite(0, 0, -.58, 1.75, .85, .32, M["nuit"], .05); boite(0, 0, -.8, 1.66, .78, .13, M["acier"], .015); boite(0, 0, -.92, 1.58, .7, .12, M["rouge"], .02)
sauver("tampon")

M = vide()  # balance : l'éthique
tour([(0, -.98), (.62, -1.0), (.62, -1.1), (0, -1.1)][::-1], M["nuit"]); tour([(0, -.84), (.42, -.86), (.42, -1.0), (0, -1.0)][::-1], M["bleu"])
cyl((0, 0, -.9), (0, 0, .95), .065, M["bleu"]); bpy.ops.mesh.primitive_uv_sphere_add(radius=.13, location=(0, 0, 1.02), segments=40, ring_count=24); fini(bpy.context.object, M["rouge"])
cyl((-1.05, 0, .78), (1.05, 0, .78), .045, M["bleu"]); cyl((0, -.12, .78), (0, .12, .78), .1, M["nuit"])
for s in (-1, 1):
    x = s*1.0
    for a in (90, 210, 330): cyl((x, 0, .76), (x+.42*math.cos(math.radians(a)), .42*math.sin(math.radians(a)), -.12), .012, M["acier"], 0, 12)
    tour([(0, -.3), (.2, -.28), (.36, -.22), (.46, -.12), (.44, -.11), (.34, -.19), (.19, -.245), (0, -.26)], M["acier"])
    boite(x, 0, -.12, .32, .22, .26, M["papier"], .02); boite(x, -.115, -.06, .32, .02, .06, M["bleu"], .003)
    for o in [o for o in bpy.data.objects if o.name.startswith("tour") and o.location.x == 0 and max(v.co.z for v in o.data.vertices) < 0 and min(v.co.z for v in o.data.vertices) > -.4]: o.location.x = x
sauver("balance")

M = vide()  # cadenas : la conformité
boite(0, 0, -.42, 1.6, .62, 1.3, M["bleu"], .1, ); boite(0, -.305, -.42, 1.2, .04, .9, M["nuit"], .015)
bpy.ops.curve.primitive_bezier_curve_add(); bpy.data.objects.remove(bpy.context.object)
cu = bpy.data.curves.new("anse", "CURVE"); cu.dimensions = "3D"; cu.bevel_depth = .12; cu.bevel_resolution = 8; sp = cu.splines.new("POLY")
pts = [(-.5, 0, .1), (-.5, 0, .55)]+[(-.5*math.cos(math.radians(a)), 0, .6+.5*math.sin(math.radians(a))) for a in range(0, 181, 8)]+[(.5, 0, .55), (.5, 0, .1)]
sp.points.add(len(pts)-1)
for q, p in zip(sp.points, pts): q.co = (*p, 1)
o = bpy.data.objects.new("anse", cu); bpy.context.collection.objects.link(o); bpy.ops.object.select_all(action="DESELECT"); o.select_set(True); bpy.context.view_layer.objects.active = o; bpy.ops.object.convert(target="MESH"); fini(bpy.context.object, M["acier"])
cyl((0, -.36, -.3), (0, -.3, -.3), .13, M["papier"]); boite(0, -.32, -.52, .1, .06, .36, M["papier"], .01)
sauver("cadenas")

M = vide()  # jauge : la performance
arc(.78, 1.15, 122, 180, .3, M["rouge"]); arc(.78, 1.15, 62, 118, .3, M["ambre"]); arc(.78, 1.15, 0, 58, .3, M["vert"])
boite(0, 0, -.2, 2.3, .42, .24, M["nuit"], .03); cyl((0, -.24, 0), (0, .2, 0), .17, M["bleu"], .02)
a = math.radians(48); cyl((0, -.2, 0), (.86*math.cos(a), -.2, .86*math.sin(a)), .045, M["bleu"])
sauver("jauge")
