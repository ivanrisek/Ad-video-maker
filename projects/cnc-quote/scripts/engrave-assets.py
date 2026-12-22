"""Engraving assets for the sign-off: height/mask maps + a real toolpath (centre lines) traced from
"POWERED BY" (text.png, Archivo) and the RISEK Technology logo (public/brand/risek-technology.png).
Out: public/textures/engrave/{mask,cut}.png, src/engrave/toolpath.json. Usage: python3 scripts/engrave-assets.py text.png"""
import sys, json, numpy as np
from PIL import Image
from scipy import ndimage as nd
from skimage.morphology import skeletonize, remove_small_objects
W, H = 2048, 1280
m = Image.open('public/brand/risek-technology.png').convert('RGBA').crop((100, 250, 1450, 720))
a = np.array(m).astype(float); L = a[..., :3].mean(2) * a[..., 3] / 255
s = 1.34; big = Image.fromarray(np.clip(L, 0, 255).astype('uint8')).resize((round(1350 * s), round(470 * s)), 3)
g = nd.gaussian_filter(np.array(big).astype(float), 1.6)
logo = np.clip((g - 82) / 26, 0, 1)
logo *= nd.binary_dilation(remove_small_objects(logo > .5, 90), iterations=2)
mask = np.zeros((H, W)); y0, x0 = 470, (W - logo.shape[1]) // 2
mask[y0:y0 + logo.shape[0], x0:x0 + logo.shape[1]] = logo
t = np.array(Image.open(sys.argv[1]).convert('L')).astype(float) / 255
mask = np.maximum(mask, t)
hard = mask > .5
# --- bevelled bright cut: walls shaded from the distance field, floor with fine cutter marks
d = nd.distance_transform_edt(hard); depth = np.clip(d / 5, 0, 1); hs = nd.gaussian_filter(depth, 1.0)
gy, gx = np.gradient(hs)
rng = np.random.default_rng(7)
yy, xx = np.mgrid[:H, :W]
marks = .05 * np.sin((xx + yy) * 1.15) + nd.gaussian_filter(rng.normal(size=(H, W)), .7) * .06
lum = .80 + marks + 2.6 * (gx * .55 + gy * .83) * -1
rgb = np.clip(lum, .12, 1)[..., None] * np.array([236, 241, 246])
Image.fromarray(np.dstack([np.clip(rgb, 0, 255), mask * 255]).astype('uint8')).save('public/textures/engrave/cut.png')
Image.fromarray((mask * 255).astype('uint8')).save('public/textures/engrave/mask.png')
# --- toolpath: skeleton graph → edges → greedy order inside left-to-right components
sk = skeletonize(hard); N8 = [(-1, 0), (1, 0), (0, -1), (0, 1), (-1, -1), (-1, 1), (1, -1), (1, 1)]
pts = set(zip(*np.where(sk)))
nb = lambda p: [(p[0] + a, p[1] + b) for a, b in N8 if (p[0] + a, p[1] + b) in pts]
deg = {p: len(nb(p)) for p in pts}
used, edges = set(), []
def walk(p, q):
    e = [p, q]; used.add((p, q)); used.add((q, p))
    while deg[e[-1]] == 2:
        n = [r for r in nb(e[-1]) if r != e[-2] and (e[-1], r) not in used]
        if not n: break
        used.add((e[-1], n[0])); used.add((n[0], e[-1])); e.append(n[0])
    return e
for p in sorted(p for p in pts if deg[p] != 2):
    for q in nb(p):
        if (p, q) not in used: edges.append(walk(p, q))
for p in sorted(pts):
    for q in nb(p):
        if (p, q) not in used: edges.append(walk(p, q))
lab, _ = nd.label(hard, structure=np.ones((3, 3)))
def info(e):
    arr = np.array(e); r = d[arr[:, 0], arr[:, 1]]
    return dict(p=arr, r=float(np.percentile(r, 90)), c=lab[tuple(arr[len(arr) // 2])], n=len(e))
E = [info(e) for e in edges]; E = [e for e in E if e['n'] > max(7, e['r'] * 1.1)]
comp = {}
for e in E: comp.setdefault(e['c'], []).append(e)
def key(c):
    ys, xs = np.where(lab == c); cy = ys.mean(); row = 0 if cy < 420 else 2 if cy > 930 else 1
    return (row, xs.mean() if row != 1 else xs.min())
out, cur = [], None
for c in sorted(comp, key=key):
    todo = comp[c][:]
    while todo:
        if cur is None: i, rev = min(((i, r) for i in range(len(todo)) for r in (0, 1)), key=lambda k: todo[k[0]]['p'][-k[1]][1])
        else: i, rev = min(((i, r) for i in range(len(todo)) for r in (0, 1)), key=lambda k: np.hypot(*(todo[k[0]]['p'][-1 if k[1] else 0] - cur)))
        e = todo.pop(i); p = e['p'][::-1] if rev else e['p']; cur = p[-1]
        q = nd.gaussian_filter1d(p.astype(float), 2, axis=0, mode='nearest')[::5]; q = np.vstack([q, p[-1:]])
        out.append(dict(w=round(e['r'] * 2 + 9, 1), row=key(c)[0], pts=[[round(float(x)), round(float(y))] for y, x in q]))
ln = [sum(np.hypot(b[0] - a[0], b[1] - a[1]) for a, b in zip(o['pts'], o['pts'][1:])) for o in out]
json.dump(dict(w=W, h=H, strokes=out), open('src/engrave/toolpath.json', 'w'), separators=(',', ':'))
print(len(out), 'strokes; length per row', [round(sum(l for l, o in zip(ln, out) if o['row'] == r)) for r in (0, 1, 2)])
# coverage check
from PIL import ImageDraw
im = Image.new('L', (W, H)); dr = ImageDraw.Draw(im)
for o in out:
    dr.line([tuple(p) for p in o['pts']], fill=255, width=round(o['w']), joint='curve')
    for p in (o['pts'][0], o['pts'][-1]): r = o['w'] / 2; dr.ellipse([p[0] - r, p[1] - r, p[0] + r, p[1] + r], fill=255)
cov = np.array(im) > 0; print('covered', round((cov & hard).sum() / hard.sum(), 4))
