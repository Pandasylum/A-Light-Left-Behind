"""blender -b --factory-startup -P etagere.py -- <dl_dir> <out_dir>"""
import os, random, sys
import bpy, bmesh
import numpy as np

SRC, OUT = sys.argv[sys.argv.index("--") + 1:]
os.makedirs(OUT, exist_ok=True)
random.seed(7)
TILE = 1.1  # mètres couverts par une répétition de texture

bpy.ops.wm.read_factory_settings(use_empty=True)
mat = bpy.data.materials.new("bois")
parts = []


def plank(x0, x1, y0, y1, z0, z1):
    lo, hi = (x0, y0, z0), (x1, y1, z1)
    size = [b - a for a, b in zip(lo, hi)]
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1)
    for v in bm.verts:
        v.co = [lo[i] + (v.co[i] + .5) * size[i] + random.uniform(-.0015, .0015) for i in range(3)]
    bmesh.ops.bevel(bm, geom=bm.edges[:], offset=.005, segments=2, affect="EDGES", profile=.5)
    bm.normal_update()
    uv = bm.loops.layers.uv.new("UVMap")
    grain = max(range(3), key=lambda i: size[i])  # le fil du bois suit la longueur
    du, dv = random.random(), random.random()
    for f in bm.faces:
        n = max(range(3), key=lambda i: abs(f.normal[i]))
        a, b = [i for i in range(3) if i != n]
        if b == grain:
            a, b = b, a
        for l in f.loops:
            l[uv].uv = (l.vert.co[a] / TILE + du, l.vert.co[b] / TILE + dv)
    me = bpy.data.meshes.new("p")
    bm.to_mesh(me)
    bm.free()
    me.materials.append(mat)
    ob = bpy.data.objects.new("p", me)
    bpy.context.scene.collection.objects.link(ob)
    parts.append(ob)


def split(a, b, n, gap=.004):
    w = (b - a - gap * (n - 1)) / n
    return [(a + i * (w + gap), a + i * (w + gap) + w) for i in range(n)]


# Mêmes cotes que etagere_basse.glb : 1,20 x 0,80 x 0,85 m, plateaux à 0,165 / 0,515 / 0,85.
for y0, y1 in split(-.4, .4, 3):
    plank(-.6, .6, y0, y1, .82, .85)
    for z0 in (.135, .485):
        plank(-.57, .57, y0, min(y1, .385), z0, z0 + .03)
for x0 in (-.6, .57):
    for y0, y1 in split(-.4, .4, 2):
        plank(x0, x0 + .03, y0, y1, 0, .82)
for z0, z1 in split(.135, .82, 5):
    plank(-.57, .57, .385, .4, z0, z1)

for o in parts:
    o.select_set(True)
bpy.context.view_layer.objects.active = parts[0]
bpy.ops.object.join()
ob = bpy.context.object
ob.name = ob.data.name = "etagere_essai"
bpy.ops.export_scene.gltf(filepath=os.path.join(OUT, "etagere_essai.glb"), export_format="GLB")


def load(name):
    im = bpy.data.images.load(os.path.join(SRC, name))
    w, h = im.size
    a = np.empty(w * h * 4, np.float32)
    im.pixels.foreach_get(a)
    return a.reshape(h, w, 4)[:, :, :3]


def save(name, a):
    h, w = a.shape[:2]
    im = bpy.data.images.new(name, w, h)
    im.pixels.foreach_set(np.dstack([np.clip(a, 0, 1), np.ones((h, w))]).astype(np.float32).ravel())
    im.filepath_raw = os.path.join(OUT, name + ".png")
    im.file_format = "PNG"
    im.save()


def noise(n, scale, seed):
    """Bruit raccordable 0..1, taches d'environ `scale` pixels."""
    r = np.random.default_rng(seed).standard_normal((n, n))
    f = np.fft.fftfreq(n)
    g = np.exp(-(f[None, :] ** 2 + f[:, None] ** 2) * (scale ** 2) * 4)
    x = np.fft.ifft2(np.fft.fft2(r) * g).real
    return (x - x.min()) / (x.max() - x.min())


def box(a, rx, ry):
    for axis, r in ((1, rx), (0, ry)):
        a = sum(np.roll(a, s, axis) for s in range(-r, r + 1)) / (2 * r + 1)
    return a


def kuwahara(a, rx, ry):
    """Aplats en coups de pinceau : moyenne du quadrant voisin le plus uni."""
    lum = a.mean(2)
    hx, hy = rx // 2, ry // 2
    m = box(a, hx, hy)
    var = box(lum ** 2, hx, hy) - box(lum, hx, hy) ** 2
    shifts = [(sy, sx) for sy in (-hy, hy) for sx in (-hx, hx)]
    best = np.argmin([np.roll(var, s, (0, 1)) for s in shifts], axis=0)
    cand = np.stack([np.roll(m, s, (0, 1)) for s in shifts])
    return np.take_along_axis(cand, best[None, :, :, None], 0)[0]


def paint(a):
    # Touches étirées dans le fil du bois (u = longueur), bords légèrement tremblés.
    n = a.shape[0]
    yy, xx = np.mgrid[0:n, 0:n]
    a = a[(yy + ((noise(n, 14, 3) - .5) * 14).astype(int)) % n,
          (xx + ((noise(n, 14, 4) - .5) * 14).astype(int)) % n]
    a = kuwahara(kuwahara(a, 18, 6), 10, 4)
    grey = a.mean(2, keepdims=True)
    a = grey + (a - grey) * 1.35  # couleurs plus franches
    a = a + (noise(n, 40, 5)[:, :, None] - .5) * np.array([.16, .10, .04])  # variations de pinceau
    return a * .9 + np.round(a * 9) / 9 * .1


def dirty(a):
    # Voile de poussière partout, crasse en plaques douces, quelques mouchetures.
    n = a.shape[0]
    grime = np.clip((noise(n, 130, 11) - .42) * 2.2, 0, 1)[:, :, None] * (.6 + .4 * noise(n, 20, 14)[:, :, None])
    dust = (.30 + .35 * noise(n, 60, 12))[:, :, None]
    specks = np.clip((noise(n, 6, 13) - .74) * 6, 0, 1)[:, :, None]
    a = a * (1 - dust) + np.array([.47, .44, .39]) * dust
    a = a * (1 - .75 * grime) + np.array([.17, .14, .09]) * .75 * grime
    return a * (1 - .6 * specks) + np.array([.09, .07, .05]) * .6 * specks


# La texture a le fil vertical : on la tourne pour qu'il suive u.
base = np.rot90(load("rough_wood_diff_1k.jpg")) * np.array([1.22, 1.02, .80])  # bois chaud
nor = np.rot90(load("rough_wood_nor_gl_1k.jpg")).copy()
nor = np.dstack([1 - nor[:, :, 1], nor[:, :, 0], nor[:, :, 2]])  # vecteurs tournés avec l'image
save("reel_propre", base)
save("reel_sale", dirty(base))
save("reel_normal", nor)
save("peint_propre", paint(base))
save("peint_sale", paint(dirty(base)))
assert abs(ob.dimensions.x - 1.2) < .01 and abs(ob.dimensions.z - .85) < .01, ob.dimensions
print("OK", len(ob.data.polygons), "faces", tuple(round(d, 3) for d in ob.dimensions))
