"""Écrit le tampon sur son dossier en STL texte léger, que GitHub affiche en 3D à tourner. Lancer : python objet_stl.py sortie.stl"""
import math, sys
F = []
def tri(a, b, c):
    u, v = [b[i]-a[i] for i in range(3)], [c[i]-a[i] for i in range(3)]; n = [u[1]*v[2]-u[2]*v[1], u[2]*v[0]-u[0]*v[2], u[0]*v[1]-u[1]*v[0]]; l = math.hypot(*n)
    if l > 1e-6: F.append(([x/l for x in n], a, b, c))
def quad(a, b, c, d): tri(a, b, c); tri(a, c, d)
def boite(x, y, z, l, p, h, rot=0):
    c, s = math.cos(math.radians(rot)), math.sin(math.radians(rot)); P = [(x+(i*l*c-j*p*s)/2, y+(i*l*s+j*p*c)/2, z+k*h) for k in (0, 1) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    quad(P[3], P[2], P[1], P[0]); quad(*P[4:]); [quad(P[i], P[(i+1) % 4], P[(i+1) % 4+4], P[i+4]) for i in range(4)]
def tour(x, y, profil, n=16):
    q = lambda r, z, i: (x+r*math.cos(2*math.pi*i/n), y+r*math.sin(2*math.pi*i/n), z)
    for (r0, z0), (r1, z1) in zip(profil, profil[1:]):
        for i in range(n): quad(q(r0, z0, i), q(r0, z0, i+1), q(r1, z1, i+1), q(r1, z1, i))
boite(0, 0, 0, 38, 48, 1.4); boite(-10, 25, 0, 15, 5, 1.4); boite(.6, -.4, 1.4, 34, 43, .5, -3); boite(0, 0, 1.9, 34, 43, .6)
boite(0, 18.3, 2.5, 34, 6, .6)
for i, l in enumerate((21, 17, 20)): boite(-13, 11-i*4.4, 2.5, 2.4, 2.4, .5); boite(-10+l/2, 11-i*4.4, 2.5, l, 1.1, .4)
boite(-9, -14, 2.5, 13, 1.1, .4); boite(-10, -18, 2.5, 10, 1.1, .4)
boite(7, -9, 2.5, 19, 9.5, 1.4, 9); boite(7, -9, 3.9, 20, 10.5, 1.4, 9); boite(7, -9, 5.3, 21, 11.5, 4, 9)
tour(7, -9, [(5, 9.3), (4.6, 10.4), (2.7, 12.6), (2, 15.5), (2.2, 18), (3.6, 21), (4.7, 24), (4.5, 26.6), (3, 28.4), (0, 29)])
# Grossi et penché vers l'arrière : la vue de départ de GitHub est très plongeante.
A, E = math.radians(-32), 2.4
def poser(p): x, y, z = p; return (E*x, E*(y*math.cos(A)-z*math.sin(A)), E*(y*math.sin(A)+z*math.cos(A)))
G, F = F, []; [tri(*(poser(p) for p in f[1:])) for f in G]
bas = min(p[2] for f in F for p in f[1:]); F = [(f[0], *((x, y, z-bas) for x, y, z in f[1:])) for f in F]
n = lambda v, d: f"{v:.{d}f}".rstrip("0").rstrip(".").replace("-0", "0") if abs(v) < .5*10**-d else f"{v:.{d}f}".rstrip("0").rstrip(".")
t = "solid audit\n"+"".join(f"facet normal {' '.join(n(x, 2) for x in nn)}\nouter loop\n"+"".join("vertex "+" ".join(n(x, 1) for x in p)+"\n" for p in s)+"endloop\nendfacet\n" for nn, *s in F)+"endsolid audit\n"
open(sys.argv[1], "w", newline="\n").write(t); print(len(F), "triangles", len(t), "octets")
