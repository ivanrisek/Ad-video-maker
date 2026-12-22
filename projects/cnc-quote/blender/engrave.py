"""Photoreal CNC engraving shot (Blender Cycles, path traced). All sizes in millimetres (x MM).
python blender/engrave.py --hdr machine_shop_01_4k.hdr --aspect tall|wide --frames 0-144 --out DIR [--scale 1] [--spp 48]
Three shots on one 145-frame timeline: A macro (POWERED), B macro (circuit "S"), C the tool finishes TECHNOLOGY and lifts."""
import bpy, sys, json, math, argparse, os
import numpy as np
from scipy import ndimage as nd
from PIL import Image
ap = argparse.ArgumentParser()
for a, d in (('hdr', ''), ('aspect', 'tall'), ('frames', '0-144'), ('out', '/tmp/x'), ('scale', 1.0), ('spp', 48)): ap.add_argument('--' + a, default=d, type=type(d))
A = ap.parse_args()
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MM = 0.001; PX = 0.1  # one artwork pixel (2048 wide) = 0.1 mm → plate 204.8 x 128 mm
TP = json.load(open(ROOT + '/src/engrave/toolpath.json')); W, H = TP['w'], TP['h']
rng = np.random.default_rng(5)

# ───────── toolpath: arc length → position ─────────
P, D, S = [], [], []; s = 0.; rowEnd = {}
for k, st in enumerate(TP['strokes']):
    q = np.array(st['pts'], float)
    if P: s += np.hypot(*(q[0] - P[-1])) * .5; P.append(q[0]); D.append(0); S.append(s)
    else: P.append(q[0]); D.append(0); S.append(0.)
    for a, b in zip(q, q[1:]):
        s += np.hypot(*(b - a)); P.append(b); D.append(1); S.append(s)
    rowEnd[st['row']] = s
P, D, S = np.array(P), np.array(D), np.array(S)
def tool(s):
    s = min(max(s, 0), S[-1]); i = min(np.searchsorted(S, s), len(S) - 1); i = max(i, 1)
    t = (s - S[i - 1]) / max(1e-6, S[i] - S[i - 1]); p = P[i - 1] + (P[i] - P[i - 1]) * t
    return p, D[i] == 1
def w3(p, z=0.): return np.array([(p[0] - W / 2) * PX, (H / 2 - p[1]) * PX, z])
CUTS = (0, 44, 87, 145)
row1 = [S[i] for i in range(len(S)) if D[i] and rowEnd[0] < S[i] <= rowEnd[1] and 900 < P[i][0] < 1010 and 640 < P[i][1] < 860]
START = (150., min(row1) + 60, S[-1] - 13 * 20.); RATE = (20., 22., 20.)
shot = lambda f: 0 if f < CUTS[1] else 1 if f < CUTS[2] else 2
def s_at(f, sh): return START[sh] + RATE[sh] * (f - CUTS[sh])
END = CUTS[2] + 13  # last cut frame
def tool3(f, sh):
    p, cut = tool(s_at(f, sh)); z = -0.32 if cut else 0.5
    q = w3(p, z)
    if sh == 2 and f > END:
        u = min(1, (f - END) / 20); e = u * u * (3 - 2 * u) if u < .5 else u * u * (3 - 2 * u)
        q = w3(tool(S[-1])[0], -0.32 + 330 * e); q[1] += 330 * e
    return q, cut and f <= END + .01

# ───────── arrival map: at which arc length each pixel gets cut ─────────
mask = np.array(Image.open(ROOT + '/public/textures/engrave/mask.png').convert('L')).astype('f') / 255
K = 2; big = lambda a, o=1: nd.zoom(a, K, order=o)
arr = np.full((H, W), 1e9, 'f'); yy, xx = np.mgrid[:H, :W]
k = 0
for st_i in range(1, len(S)):
    if not D[st_i]: k += 1; continue
    a, b = P[st_i - 1], P[st_i]; r = TP['strokes'][k]['w'] / 2 + 1; n = max(1, int(np.hypot(*(b - a)) // 2))
    for j in range(n + 1):
        c = a + (b - a) * j / n; sv = S[st_i - 1] + (S[st_i] - S[st_i - 1]) * j / n
        y0, y1, x0, x1 = int(c[1] - r), int(c[1] + r) + 2, int(c[0] - r), int(c[0] + r) + 2
        d = (yy[y0:y1, x0:x1] - c[1]) ** 2 + (xx[y0:y1, x0:x1] - c[0]) ** 2 <= r * r
        w = arr[y0:y1, x0:x1]; w[d] = np.minimum(w[d], sv)
miss = arr > 1e8; idx = nd.distance_transform_edt(miss, return_distances=False, return_indices=True); arr = arr[tuple(idx)]
sm = nd.gaussian_filter(big(mask), 1.0)
sd = nd.distance_transform_edt(sm > .5) - nd.distance_transform_edt(sm <= .5)  # signed distance, half px
prof = np.clip((sd + 1) / 5, 0, 1)                      # groove wall
burr = np.exp(-((sd + 3.0) / 1.8) ** 2) * (.6 + .8 * nd.gaussian_filter(rng.normal(size=sm.shape), 3) * 6)
arrB = nd.zoom(arr, K, order=0)
scal = np.sin(arrB * .55) * .5 + nd.gaussian_filter(rng.normal(size=sm.shape), 1.2) * 1.2  # feed marks follow the path

# ───────── scene ─────────
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene; sc.render.engine = 'CYCLES'; cy = sc.cycles
cy.device = 'CPU'; cy.samples = A.spp; cy.use_adaptive_sampling = True; cy.adaptive_threshold = .05; cy.use_denoising = True; cy.denoiser = 'OPENIMAGEDENOISE'
cy.max_bounces = 6; cy.diffuse_bounces = 2; cy.glossy_bounces = 4; cy.transmission_bounces = 2; cy.sample_clamp_indirect = 6; cy.sample_clamp_direct = 40; cy.caustics_reflective = False
sc.render.use_persistent_data = True; sc.render.use_motion_blur = True; sc.render.motion_blur_shutter = .45
sc.render.resolution_x, sc.render.resolution_y = (1080, 1920) if A.aspect == 'tall' else (1920, 1080); sc.render.resolution_percentage = round(A.scale * 100)
sc.render.fps = 30; sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'; sc.view_settings.exposure = .25
sc.render.image_settings.file_format = 'JPEG'; sc.render.image_settings.quality = 97
wd = bpy.data.worlds.new('w'); sc.world = wd; wd.use_nodes = True; nt = wd.node_tree
env = nt.nodes.new('ShaderNodeTexEnvironment'); env.image = bpy.data.images.load(A.hdr); mp = nt.nodes.new('ShaderNodeMapping'); tc = nt.nodes.new('ShaderNodeTexCoord')
nt.links.new(tc.outputs['Generated'], mp.inputs[0]); nt.links.new(mp.outputs[0], env.inputs[0]); bg = nt.nodes['Background'] if 'Background' in nt.nodes else nt.nodes.new('ShaderNodeBackground')
out = next((n for n in nt.nodes if n.type == 'OUTPUT_WORLD'), None) or nt.nodes.new('ShaderNodeOutputWorld')
nt.links.new(env.outputs[0], bg.inputs[0]); nt.links.new(bg.outputs[0], out.inputs[0]); bg.inputs[1].default_value = .55

def mat(name, color, rough, metal=1., noise=0., nscale=400., bump=0., aniso=0., stretch=None, spec=None):
    m = bpy.data.materials.new(name); m.use_nodes = True; t = m.node_tree; b = next(n for n in t.nodes if n.type == 'BSDF_PRINCIPLED')
    b.inputs['Base Color'].default_value = (*color, 1); b.inputs['Roughness'].default_value = rough; b.inputs['Metallic'].default_value = metal; b.inputs['Anisotropic'].default_value = aniso
    if spec is not None: b.inputs['Specular IOR Level'].default_value = spec
    if noise or bump:
        co = t.nodes.new('ShaderNodeTexCoord'); ma = t.nodes.new('ShaderNodeMapping'); ma.inputs['Scale'].default_value = stretch or (1, 1, 1); no = t.nodes.new('ShaderNodeTexNoise')
        no.inputs['Scale'].default_value = nscale; no.inputs['Detail'].default_value = 8
        t.links.new(co.outputs['Object'], ma.inputs[0]); t.links.new(ma.outputs[0], no.inputs['Vector'])
        mr = t.nodes.new('ShaderNodeMapRange'); mr.inputs[1].default_value = .3; mr.inputs[2].default_value = .7; mr.inputs[3].default_value = rough - noise; mr.inputs[4].default_value = rough + noise
        t.links.new(no.outputs[0], mr.inputs[0]); t.links.new(mr.outputs[0], b.inputs['Roughness'])
        if bump: bu = t.nodes.new('ShaderNodeBump'); bu.inputs['Strength'].default_value = bump; bu.inputs['Distance'].default_value = .0001; t.links.new(no.outputs[0], bu.inputs['Height']); t.links.new(bu.outputs[0], b.inputs['Normal'])
    return m
M = dict(
    carbide=mat('carbide', (.42, .42, .44), .2, noise=.06, nscale=900), steel=mat('steel', (.56, .57, .58), .24, noise=.1, nscale=260, bump=.05),
    nut=mat('nut', (.30, .30, .31), .34, noise=.12, nscale=300, bump=.08), body=mat('body', (.45, .46, .47), .33, noise=.12, nscale=120, stretch=(1, 1, .03), bump=.06),
    table=mat('table', (.20, .205, .215), .38, noise=.05, nscale=1, stretch=(30, 2600, 2600), bump=.10), slot=mat('slot', (.05, .05, .05), .6, metal=.5),
    screw=mat('screw', (.035, .035, .04), .36, metal=.6, noise=.1, nscale=500), copper=mat('copper', (.72, .40, .24), .28, noise=.12, nscale=300), rubber=mat('rubber', (.02, .02, .022), .55, metal=0),
    chip=mat('chip', (.86, .87, .88), .22, noise=.08, nscale=2000), side=mat('side', (.02, .022, .026), .38, metal=.35, noise=.08, nscale=500), housing=mat('housing', (.62, .63, .63), .42, metal=0, noise=.05, nscale=200))

def mesh_obj(name, v, f, m, smooth=30):
    me = bpy.data.meshes.new(name); me.from_pydata([tuple(np.array(p) * MM) for p in v], [], f); me.update(); o = bpy.data.objects.new(name, me); sc.collection.objects.link(o); me.materials.append(m)
    if smooth:
        for p in me.polygons: p.use_smooth = True
        me.set_sharp_from_angle(angle=math.radians(smooth))
    return o
def lathe(name, prof, m, n=96, notch=None):
    v, f = [], []
    for r, z in prof:
        for i in range(n):
            a = 2 * math.pi * i / n; rr = r * (notch(a, z) if notch else 1); v.append((rr * math.cos(a), rr * math.sin(a), z))
    for j in range(len(prof) - 1):
        for i in range(n): f.append((j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i))
    f.append(tuple(range(n))[::-1]); f.append(tuple((len(prof) - 1) * n + i for i in range(n)))
    return mesh_obj(name, v, f, m)
def box(name, c, d, m, bev=.6):
    x, y, z = [q / 2 for q in d]; v = [(c[0] + a * x, c[1] + b * y, c[2] + e * z) for a in (-1, 1) for b in (-1, 1) for e in (-1, 1)]
    o = mesh_obj(name, v, [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)], m, 0)
    if bev: b = o.modifiers.new('b', 'BEVEL'); b.width = bev * MM; b.segments = 3
    return o

# plate top: real displaced geometry, uploaded per frame
gx, gy = W, H
X, Y = np.meshgrid((np.arange(gx) + .5 - W / 2) * PX, (H / 2 - np.arange(gy) - .5) * PX)
me = bpy.data.meshes.new('top'); me.vertices.add(gx * gy); I = np.arange(gx * gy).reshape(gy, gx)
q = np.stack([I[:-1, :-1], I[1:, :-1], I[1:, 1:], I[:-1, 1:]], -1).reshape(-1, 4).astype('i')
me.loops.add(q.size); me.loops.foreach_set('vertex_index', q.ravel()); me.polygons.add(len(q)); me.polygons.foreach_set('loop_start', np.arange(0, q.size, 4, dtype='i'))
uv = me.uv_layers.new(name='uv'); U = np.stack([(q % gx + .5) / gx, 1 - (q // gx + .5) / gy], -1).astype('f'); uv.data.foreach_set('uv', U.ravel()); me.polygons.foreach_set('use_smooth', np.ones(len(q), bool))
top = bpy.data.objects.new('top', me); sc.collection.objects.link(top); top.cycles.use_motion_blur = False
co = np.zeros((gy, gx, 3), 'f'); co[..., 0] = X * MM; co[..., 1] = Y * MM
atA = me.attributes.new('alu', 'FLOAT', 'POINT')
m = mat('top', (.010, .011, .014), .36, metal=0, noise=.03, nscale=5000); t = m.node_tree; b1 = next(n for n in t.nodes if n.type == 'BSDF_PRINCIPLED'); b1.inputs['Specular IOR Level'].default_value = .75
# fine satin brushing + handling scratches on the anodising
co_ = t.nodes.new('ShaderNodeTexCoord'); ma = t.nodes.new('ShaderNodeMapping'); ma.inputs['Scale'].default_value = (40, 5200, 1); no = t.nodes.new('ShaderNodeTexNoise'); no.inputs['Scale'].default_value = 1; no.inputs['Detail'].default_value = 5
bu = t.nodes.new('ShaderNodeBump'); bu.inputs['Strength'].default_value = .10; bu.inputs['Distance'].default_value = .00006
t.links.new(co_.outputs['Object'], ma.inputs[0]); t.links.new(ma.outputs[0], no.inputs['Vector']); t.links.new(no.outputs[0], bu.inputs['Height']); t.links.new(bu.outputs[0], b1.inputs['Normal'])
b2 = t.nodes.new('ShaderNodeBsdfPrincipled'); b2.inputs['Base Color'].default_value = (.83, .84, .85, 1); b2.inputs['Metallic'].default_value = 1; b2.inputs['Roughness'].default_value = .30
tx = t.nodes.new('ShaderNodeAttribute'); tx.attribute_name = 'alu'
mx = t.nodes.new('ShaderNodeMixShader'); t.links.new(tx.outputs['Fac'], mx.inputs[0]); t.links.new(b1.outputs[0], mx.inputs[1]); t.links.new(b2.outputs[0], mx.inputs[2])
t.links.new(mx.outputs[0], next(n for n in t.nodes if n.type == 'OUTPUT_MATERIAL').inputs[0]); me.materials.append(m)
def cut_state(s):
    on = np.clip((s - arrB) / 3 + .5, 0, 1)
    z = (-.35 + .007 * scal) * prof * on + .035 * burr * on * (sd < 0)
    co[..., 2] = z[::K, ::K] * MM; me.vertices.foreach_set('co', co.ravel()); me.update()
    alu = np.clip((sd + 2.2) / 2, 0, 1) * on
    me.attributes['alu'].data.foreach_set('value', alu[::K, ::K].astype('f').ravel()); me.update()

box('plate', (0, 0, -4.3), (W * PX + .02, H * PX + .02, 7.4), M['side'], 0); box('rim', (0, 0, -4.4), (W * PX + .5, H * PX + .5, 7.2), M['side'], .4)
for a in (-1, 1):
    for b in (-1, 1):
        x, y = a * (W * PX / 2 - 8), b * (H * PX / 2 - 8)
        hexv = lambda ang, z: 1.
        o = lathe('head', [(4.0, .02), (4.25, .3), (4.25, 3.6), (3.9, 4.0), (2.45, 4.0), (2.2, 3.7)], M['screw'], notch=None); o.location = (x * MM, y * MM, 0)
        o = lathe('sock', [(2.2, 1.2), (2.2, 3.72)], M['slot'], n=6); o.location = (x * MM, y * MM, 0)
        o = lathe('washer', [(6.2, 0), (6.4, .15), (6.4, .8), (6.2, 1.0)], M['steel']); o.location = (x * MM, y * MM, 0)
# machine table with T-slots, a parallel under the plate, chips lying around
for i in range(-9, 10): box('t', (0, i * 40 + 12, -25), (1400, 27, 24), M['table'], .8)
box('tb', (0, 0, -44), (1400, 900, 20), M['slot'], 0); box('par', (0, 0, -10.5), (W * PX - 24, H * PX - 20, 5), M['steel'], .4)

# spindle: everything hangs from `rig` (moves), `spin` rotates
rig = bpy.data.objects.new('rig', None); spin = bpy.data.objects.new('spin', None); sc.collection.objects.link(rig); sc.collection.objects.link(spin); spin.parent = rig
def flute(R=1.05, L=13., n=72, m=150):
    v, f = [], []
    for j in range(m + 1):
        z = L * j / m; tw = z / (R * 9.5) * 2 * math.pi
        for i in range(n):
            u = (2 * i / n) % 1; r = R * (.50 + .5 * min(1, (u / .62)) ** .8) if u < .93 else R * (1 - .5 * (u - .93) / .07); r = min(r, R)
            a = 2 * math.pi * i / n + tw; v.append((r * math.cos(a), r * math.sin(a), z))
    for j in range(m):
        for i in range(n): f.append((j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i))
    f.append(tuple(range(n))[::-1]); return mesh_obj('flute', v, f, M['carbide'], 35)
six = lambda a, z: 1 - .085 * (abs(math.sin(3 * a)) > .93) * (8 < z - 24 < 17)
for o in (flute(), lathe('shank', [(1.02, 12.6), (1.1, 13), (3, 17), (3, 27)], M['carbide']),
          lathe('nut', [(3.05, 25.2), (6.2, 24.2), (8.6, 24.2), (9.2, 24.6), (13.4, 29.5), (14, 30.4), (14, 41.5), (13.4, 42)], M['nut'], n=240, notch=six),
          lathe('collet', [(3.02, 24.0), (3.3, 23.4), (6.0, 23.4), (6.15, 24.3)], M['steel']),
          lathe('nose', [(12, 41.8), (15.4, 42), (16, 42.6), (16, 49), (15.4, 49.6)], M['steel'])): o.parent = spin
for o in (lathe('sp1', [(17, 50.6), (23.4, 50.6), (24.4, 51.6), (24.4, 60), (25, 60.6), (38.5, 60.6), (40, 62), (40, 760), (39, 761)], M['body'], n=160),
          lathe('ring', [(40.4, 74), (41, 74.6), (41, 78), (40.4, 78.6)], M['rubber'], n=160),
          box('clamp', (0, 60, 420), (150, 120, 330), M['housing'], 3), box('zplate', (0, 130, 420), (170, 26, 420), M['housing'], 3)): o.parent = rig
for a in range(6):
    o = lathe('bolt', [(2.6, 57.6), (2.9, 57.9), (2.9, 60.8)], M['screw'], n=48); o.location = tuple(np.array((32 * math.cos(a * math.pi / 3 + .3), 32 * math.sin(a * math.pi / 3 + .3), 0)) * MM); o.parent = rig
cu = bpy.data.curves.new('noz', 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = 1.6 * MM; cu.bevel_resolution = 8; cu.resolution_u = 24; cu.use_fill_caps = True; sp_ = cu.splines.new('BEZIER'); pts = [(30, 12, 66), (31, 10, 40), (13.5, 4.5, 13)]; sp_.bezier_points.add(2)
for bp, p, h in zip(sp_.bezier_points, pts, ((0, 0, 12), (1, 0, 13), (7, 2.4, 11))): bp.co = tuple(np.array(p) * MM); bp.handle_left = tuple((np.array(p) + h) * MM); bp.handle_right = tuple((np.array(p) - h) * MM)
o = bpy.data.objects.new('noz', cu); sc.collection.objects.link(o); cu.materials.append(M['copper']); o.parent = rig
o = lathe('fit', [(3.2, 58), (3.6, 58.4), (3.6, 63), (3.2, 63.4)], M['steel'], n=6); o.location = (30 * MM, 12 * MM, 0); o.parent = rig

# chips: small curled shavings
VAR = []
for vi in range(7):
    n = 10; tr = rng.uniform(150, 330) * math.pi / 180; R = rng.uniform(.25, .6); wdt = rng.uniform(.25, .6); pitch = rng.uniform(.1, .5); v, f = [], []
    for i in range(n + 1):
        a = tr * i / n; r = R * (1 + .25 * i / n)
        for e in (0, 1): v.append((r * math.cos(a), r * math.sin(a), pitch * i / n + e * wdt * (1 - .5 * abs(i / n - .5))))
    for i in range(n): f.append((2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2))
    o = mesh_obj('chipv', v, f, M['chip'], 60); so = o.modifiers.new('s', 'SOLIDIFY'); so.thickness = .06 * MM; VAR.append(o.data); so_mod = True
    dg = bpy.context.evaluated_depsgraph_get(); ev = bpy.data.meshes.new_from_object(o.evaluated_get(dg)); VAR[-1] = ev; bpy.data.objects.remove(o)
CH = []
def mkchip(i):
    o = bpy.data.objects.new('chip', VAR[i % 7]); sc.collection.objects.link(o); o.rotation_mode = 'XYZ'; return o
NF, NS = 130, 420
FLY = [mkchip(i) for i in range(NF)]; SET = [mkchip(i) for i in range(NS)]
rs = np.random.default_rng(11); JR = rs.random((NS, 8)); JF = rs.random((NF, 8))
def key(o, f, loc, rot, sc_):
    o.location = tuple(np.array(loc) * MM); o.rotation_euler = rot; o.scale = (sc_,) * 3
    o.keyframe_insert('location', frame=f); o.keyframe_insert('rotation_euler', frame=f); o.keyframe_insert('scale', frame=f)
def lin(o):
    ad = o.animation_data
    if ad and ad.action:
        try: fcs = ad.action.fcurves
        except AttributeError: fcs = [c for l in ad.action.layers for st in l.strips for bag in st.channelbags for c in bag.fcurves]
        for c in fcs:
            for kp in c.keyframe_points: kp.interpolation = 'LINEAR'
def chips(f, sh):
    for i, o in enumerate(FLY):
        o.animation_data_clear(); life = 5 + 7 * JF[i, 0]; ph = JF[i, 1] * life; n = math.floor((f + ph) / life); born = n * life - ph
        g = np.random.default_rng(i * 977 + n * 31 + sh).random(8); p, cut = tool3(max(born, CUTS[sh] - 12), sh)
        if not cut: key(o, f, (0, 0, -500), (0, 0, 0), .001); continue
        a = g[0] * 2 * math.pi; v = 2 + 13 * g[1] ** 1.6; vz = 3 + 11 * g[2]; sz = .45 + .9 * g[3] ** 2
        for df in (-.5, 0, .5):
            ag = max(0, f + df - born); z = vz * ag - 5.45 * ag * ag * .55
            if z < .3: z = .3
            key(o, f + df, (p[0] + math.cos(a) * v * ag, p[1] + math.sin(a) * v * ag, z), (g[4] * 6 + ag * 2.1 * g[5], g[6] * 6 + ag * 1.7, g[7] * 6 + ag), sz)
        lin(o)
    s_now = s_at(min(f, END), sh)
    for i, o in enumerate(SET):  # settled along the freshly cut path, blown off the plate over time
        back = (900 if sh < 2 else 1500) * JR[i, 0] ** 1.7; sv = round(START[sh] / 40) * 40 - 900 + (i * 7.3 % (900 + RATE[sh] * 44)) if sh < 2 else S[-1] - back
        p, _ = tool(sv); vis = sv < s_now - 15 and sv > 0 and (sh < 2 or i < 45)
        a = JR[i, 1] * 6.28; d = .8 + 13 * JR[i, 2] ** 1.8; q = w3(p, .12 + .2 * JR[i, 3]); o.animation_data_clear()
        o.location = tuple(np.array((q[0] + math.cos(a) * d - 3, q[1] + math.sin(a) * d - 2, q[2] if vis else -500)) * MM)
        o.rotation_euler = (1.57 * (JR[i, 4] > .4) + JR[i, 5] * .5, JR[i, 6] * .6, JR[i, 7] * 6.28); o.scale = ((.35 + .75 * JR[i, 3] ** 2) * (1 if vis else .001),) * 3

# lights: large soft key from behind, narrow strip for the edge glint
def area(loc, tgt, size, size_y, e, col):
    l = bpy.data.lights.new('a', 'AREA'); l.shape = 'RECTANGLE'; l.size = size * MM; l.size_y = size_y * MM; l.energy = e; l.color = col; o = bpy.data.objects.new('a', l); sc.collection.objects.link(o); o.location = tuple(np.array(loc) * MM)
    from mathutils import Vector
    o.rotation_euler = (Vector(tgt) * MM - o.location).to_track_quat('-Z', 'Y').to_euler(); return o
KEY = area((-420, 480, 520), (0, 0, 0), 420, 260, 5.5, (1, .95, .88)); area((520, -120, 330), (0, 0, 0), 120, 420, 2.2, (.78, .88, 1))

cam = bpy.data.cameras.new('c'); co_cam = bpy.data.objects.new('c', cam); sc.collection.objects.link(co_cam); sc.camera = co_cam; cam.clip_start = .002; cam.clip_end = 100; cam.dof.use_dof = True; cam.dof.aperture_blades = 9
tall = A.aspect == 'tall'
from mathutils import Vector
def smooth_tool(f, sh): return np.mean([w3(tool(s_at(f + d, sh))[0]) for d in np.linspace(-14, 14, 29)], 0)
def camera(f):
    sh = shot(f); u = (f - CUTS[sh]) / (CUTS[sh + 1] - CUTS[sh]); e = 1 - (1 - min(1, (f - CUTS[2]) / 38)) ** 3 if sh == 2 else 0  # C settles at frame 125, the hold is a still
    KEY.location = tuple(np.array(((-420, 420, -420)[sh], 480, 520)) * MM); KEY.rotation_euler = (-KEY.location).to_track_quat('-Z', 'Y').to_euler()
    if sh == 0: az, el, d, lens, fs = -34 + 9 * u, 21 + 3 * u, (150 if tall else 118) - 6 * u, 60, 9; t = smooth_tool(f, 0) + (-5 if tall else -7, 0, 6 if tall else 4)
    elif sh == 1: az, el, d, lens, fs = 30 - 7 * u, 33 + 3 * u, (165 if tall else 128) + 5 * u, 60, 9; t = smooth_tool(f, 1) + (-2, -1, 4 if tall else 3)
    else: az, el, d, lens, fs = -9 * (1 - e), 56 + 5 * e, ((640 if tall else 415) - 30 * e), 50, 16; t = np.array((0, 0 if tall else 2, 0))
    a, l = math.radians(az), math.radians(el); jit = .16 * np.array([math.sin(f * .31) + .5 * math.sin(f * .83 + 1), math.sin(f * .37 + 2) + .4 * math.sin(f * .71), .6 * math.sin(f * .29 + 4)])
    if sh == 2: jit = jit * (1 - e)
    c = t + np.array([math.sin(a) * math.cos(l), -math.cos(a) * math.cos(l), math.sin(l)]) * d + jit
    co_cam.location = tuple(c * MM); dr = Vector(t * MM) - co_cam.location; co_cam.rotation_mode = 'QUATERNION'; co_cam.rotation_quaternion = dr.to_track_quat('-Z', 'Y'); cam.lens = lens; cam.dof.aperture_fstop = fs
    fp = tool3(f, sh)[0] if sh < 2 else np.zeros(3); fp = np.array([fp[0], fp[1], 0]); cam.dof.focus_distance = float((Vector(fp * MM) - co_cam.location).dot(dr.normalized()))
    mp.inputs['Rotation'].default_value = (0, 0, math.radians((200, 60, 200)[sh])); bg.inputs[1].default_value = (.6, .6, .42)[sh]

def render(f):
    sh = shot(f); sc.render.resolution_percentage = round(100 * A.scale * (1.28 if sh == 2 else 1)); cut_state(s_at(min(f, END) if sh == 2 else f, sh)); camera(f); chips(f, sh)
    rig.animation_data_clear(); spin.animation_data_clear()
    for df in (-.5, -.25, 0, .25, .5):
        rig.location = tuple(tool3(f + df, sh)[0] * MM); rig.keyframe_insert('location', frame=f + df)
        spin.rotation_euler = (0, 0, -(f * 2.399 + df * 5.6)); spin.keyframe_insert('rotation_euler', frame=f + df)
    lin(rig); lin(spin)
    for o in spin.children: o.cycles.use_motion_blur = True; o.cycles.motion_steps = 4
    sc.frame_set(f); sc.render.filepath = f'{A.out}/{f:04d}.jpg'; cy.seed = f; cy.samples = A.spp if sh == 2 else max(8, round(A.spp * .65)); bpy.ops.render.render(write_still=True)
fr = []
for r in A.frames.split(','):
    a, _, b = r.partition('-'); fr += range(int(a), int(b or a) + 1)
import time
for f in fr:
    if os.path.exists(f'{A.out}/{f:04d}.jpg'): continue
    t0 = time.time(); render(f); print('FRAME', f, round(time.time() - t0, 1), flush=True)
