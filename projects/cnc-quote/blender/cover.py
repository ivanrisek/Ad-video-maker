"""Engraved cover plate: the scene of engrave.py (spindle, table, materials, light) with the CNC.Quote artwork cut into the plate.
python blender/cover.py --hdr machine_shop_01.hdr --out DIR [--scale 1] [--spp 64]   (first: node scripts/cover-mask.cjs)"""
import os, re
HERE = os.path.dirname(os.path.abspath(__file__)); src = open(HERE + '/engrave.py').read()
def swap(a, b, new):
    global src
    i = src.index(a); j = src.index(b, i); src = src[:i] + new + src[j:]
swap("mask = np.array(Image.open", "# ───────── scene", '''W, H = 1700, 3400; K = 2
im = np.array(Image.open(ROOT + '/public/textures/engrave/cover-mask.png').convert('L')).astype('f') / 255
lgf = Image.open(ROOT + '/public/textures/engrave/mask.png').convert('L').crop((150, 475, 1898, 1100)); LX, LY, LW, LH = 425, 2366, 450, 262   # RISEK logo, stretched to cancel the camera's foreshortening
im[2250:] = 0; IMP = im.copy(); IMP[LY:LY + LH, LX:LX + LW] = np.asarray(lgf.resize((LW, LH), 3)).astype('f') / 255   # laser-marked: full-resolution texture in the material, no relief
# circuit traces in the style of the RISEK "S": from the maker logo, around the lettering, up to the Q mark (plate px, 45° bends, ring at the end)
ROOTED = [[(647, 2380), (647, 2117), (540, 2010)],   # these grow out of the logo's own ring nodes, thin like its lines, then widen
  [(634.7, 2401), (634.7, 2310), (508.7, 2184), (470, 2184), (410, 2124), (410, 2010)],
  [(622.6, 2421), (622.6, 2350), (500.6, 2228), (400, 2228), (322, 2150), (322, 1610), (270, 1558), (270, 1182), (340, 1112), (340, 960)],
  [(659.8, 2401), (659.8, 2254), (759.8, 2154), (900, 2154), (990, 2064), (990, 2004)],
  [(671.2, 2421), (671.2, 2311), (770.2, 2212), (980, 2212), (1040, 2152), (1300, 2152), (1378, 2074), (1378, 1610), (1430, 1558), (1430, 1182), (1360, 1112), (1360, 950)],
  [(599.5, 2474), (599.5, 2397), (479.5, 2277), (370, 2277)], [(682, 2459), (682, 2366), (778, 2270), (930, 2270)]]
TRACES = [[(647, 2170), (740, 2077), (740, 2010)],
  [(716, 938), (580, 938), (480, 838), (480, 770)], [(730, 984), (610, 984), (530, 1064), (420, 1064)], [(728, 892), (650, 892), (570, 812), (570, 782)],
  [(1010, 1090), (1110, 1090), (1200, 1000), (1200, 850)], [(1000, 1130), (1250, 1130), (1290, 1090), (1290, 1030)],
  [(270, 1100), (270, 632), (340, 562), (340, 420)], [(1430, 1100), (1430, 652), (1360, 582), (1360, 430)], [(300, 900), (300, 720), (400, 620), (470, 620)], [(1400, 880), (1400, 760), (1310, 670), (1240, 670)]]
from PIL import ImageDraw
def draw_traces(size, sc_, ox, oy):   # plate px → an image of the given size (scale sc_, origin ox, oy)
    img = Image.new('L', size); d = ImageDraw.Draw(img)
    for q_, root in [(q, 1) for q in ROOTED] + [(q, 0) for q in TRACES]:
        L_ = 0
        for (a, b), (a2, b2) in zip(q_, q_[1:]):
            n_ = max(1, int(math.hypot(a2 - a, b2 - b) * 2))
            for k_ in range(n_ + 1):
                x, y = a + (a2 - a) * k_ / n_, b + (b2 - b) * k_ / n_; g_ = L_ + math.hypot(x - a, y - b); w_ = (2.4 + 4.1 * min(1, g_ / 170) if root else 6.5) / 2
                d.ellipse([(x - w_ - ox) * sc_, (y - w_ - oy) * sc_, (x + w_ - ox) * sc_, (y + w_ - oy) * sc_], fill=255)
            L_ += math.hypot(a2 - a, b2 - b)
    for q_ in ROOTED + TRACES:
        a, b = q_[-1]
        for r_, c_ in ((17, 255), (9, 0)): d.ellipse([(a - r_ - ox) * sc_, (b - r_ - oy) * sc_, (a + r_ - ox) * sc_, (b + r_ - oy) * sc_], fill=c_)
    return img
TR = np.array(draw_traces((W * 2, H * 2), 2, 0, 0).resize((W, H), 3)).astype('f') / 255
keep = np.ones((H, W), 'f'); keep[:2250][nd.binary_dilation(im[:2250] > .3, iterations=20)] = 0; keep[2350:] = 0; TR *= keep; im = np.maximum(im, TR)   # never closer than 2 mm to the lettering; below y 2350 the laser texture takes over
dot = np.array(Image.open(ROOT + '/public/textures/engrave/cover-dot.png').convert('L')).astype('f') / 255
# the small logo is really cut too, on its own mesh four times finer (0.025 mm grid): V-shaped walls, flat floor in the wide strokes
R4, PX0, PY0, PW, PH = 4, 405, 2300, 490, 340
lg_ = Image.new('L', (PW * R4, PH * R4)); lg_.paste(lgf.resize((LW * R4, LH * R4), 3), ((LX - PX0) * R4, (LY - PY0) * R4))
MH = nd.gaussian_filter(np.maximum(np.asarray(lg_), np.asarray(draw_traces(lg_.size, R4, PX0, PY0))).astype('f') / 255, .8)
SDH = (nd.distance_transform_edt(MH > .5) - nd.distance_transform_edt(MH <= .5)) * .1 / R4   # mm from the edge
sm = nd.zoom(im, K, order=1); sm[:2250 * K] = nd.gaussian_filter(sm[:2250 * K], 1.0)
# spray paint: a burst from the tipped can over the right part of the maker logo; coverage 0..1 + film thickness
from PIL import ImageDraw
gp = np.random.default_rng(8); PC = np.array((908., 2572.)); NZ = np.array((1128., 2262.))   # centre of the burst, nozzle (plate px)
Yp, Xp = np.mgrid[:H, :W]; ang = np.arctan2(Yp - PC[1], Xp - PC[0]); wob = nd.gaussian_filter(gp.normal(size=(H // 10, W // 10)), 3); wob = nd.zoom(wob / wob.std(), 10, order=1)
rad = np.hypot((Xp - PC[0]) / 1.12, Yp - PC[1]) + 16 * wob
core = np.clip((140 - rad) / 100, 0, 1) ** 1.2 * .93
mist = np.clip(1 - rad / 330, 0, 1) ** 2.2; grain = nd.gaussian_filter(gp.random((H, W)), .7); grain = (grain - grain.mean()) / grain.std()
core = np.maximum(core, np.clip((grain - 2.3 + 2.9 * mist) * 1.5, 0, 1) * (mist > .01))
ly = Image.new('L', (W * 2, H * 2)); dr_ = ImageDraw.Draw(ly)
for n_, s_, r0, r1 in ((1500, 150, .7, 1.7), (260, 200, 1.5, 4.), (34, 210, 4., 9.)):
    for _ in range(n_):
        a_ = gp.random() * 6.283; q_ = abs(gp.normal()) * s_ + 40; x_, y_ = PC[0] + math.cos(a_) * q_ * 1.15, PC[1] + math.sin(a_) * q_; e_ = r0 + (r1 - r0) * gp.random() ** 2; dr_.ellipse([2 * (x_ - e_), 2 * (y_ - e_), 2 * (x_ + e_), 2 * (y_ + e_)], fill=255)
for _ in range(22):   # flung droplets with a tail
    a_ = gp.random() * 6.283; q_ = 170 + 150 * gp.random(); l_ = 10 + 34 * gp.random(); u_ = np.array((math.cos(a_), math.sin(a_))); p_ = PC + u_ * q_; e_ = 2.2 + 3 * gp.random()
    dr_.line([tuple(2 * p_), tuple(2 * (p_ + u_ * l_))], fill=255, width=max(2, round(e_ * 1.3))); p_ = p_ + u_ * l_; dr_.ellipse([*(2 * (p_ - e_)), *(2 * (p_ + e_))], fill=255)
for dx_, dy_, e_ in ((0, 0, 21), (-17, 9, 15), (14, 15, 13), (-30, 24, 7), (6, 34, 5)): x_, y_ = NZ + (dx_, dy_); dr_.ellipse([2 * (x_ - e_ * 1.2), 2 * (y_ - e_), 2 * (x_ + e_ * 1.2), 2 * (y_ + e_)], fill=255)   # drip under the nozzle
drops = np.array(ly.resize((W, H), 3)).astype('f') / 255
THKF = lambda drops: .035 * core + .16 * nd.gaussian_filter(drops, 1.6) + .22 * nd.gaussian_filter(drops, 6) * drops
PNT = np.maximum(core * (1 - .62 * (IMP > .45)), drops * (1 - .45 * (IMP > .45)))
tx_ = np.zeros((H, W), 'f'); tx_[2558:2598, LX:LX + LW] = IMP[2558:2598, LX:LX + LW] > .3; tx_ = np.clip(nd.gaussian_filter(nd.binary_dilation(tx_ > 0, iterations=7).astype('f'), 3), 0, 1); PNT *= 1 - .8 * tx_; drops *= 1 - .8 * tx_   # keep the small TECHNOLOGY line legible
#   # thinner over the bright metal: the logo stays readable
sd = nd.distance_transform_edt(sm > .5) - nd.distance_transform_edt(sm <= .5)
fine = np.zeros(sm.shape, 'f'); fine[2360 * K:] = 1   # shallow, crisp cut for the small logo
prof = np.where(fine > 0, .55 * np.clip((sd + 1) / 2, 0, 1), np.clip((sd + 1) / 3.5, 0, 1)); burr = np.exp(-((sd + 3.0) / 1.8) ** 2) * (.6 + .8 * nd.gaussian_filter(rng.normal(size=sm.shape), 3) * 6)
scal = np.sin(sd * .8) * .5 + nd.gaussian_filter(rng.normal(size=sm.shape), 1.2) * 1.2
''')
swap("def cut_state(s):", "box('plate'", '''z = (-.45 + .007 * scal) * prof + .03 * burr * (sd < 0) * (1 - fine)
co[..., 2] = (z[::K, ::K] + THKF(drops)) * MM; me.vertices.foreach_set('co', co.ravel())
me.attributes['alu'].data.foreach_set('value', (np.where(fine > 0, np.clip((sd + .6) / 1.4, 0, 1), np.clip((sd + 2.2) / 2, 0, 1))[::K, ::K] * (1 - .48 * (nd.maximum_filter(TR, 5) > .1) * np.where(np.arange(H)[:, None] > 2200, np.clip((2350 - np.arange(H)[:, None]) / 150, 0, 1), 1))).astype('f').ravel())
me.attributes.new('dot', 'FLOAT', 'POINT').data.foreach_set('value', np.clip(nd.maximum_filter(dot, 5) * (sd[::K, ::K] > 1.5), 0, 1).astype('f').ravel()); me.update()
b3 = t.nodes.new('ShaderNodeBsdfPrincipled'); b3.inputs['Base Color'].default_value = (.03, .50, .72, 1); b3.inputs['Roughness'].default_value = .22; b3.inputs['Emission Color'].default_value = (.03, .50, .72, 1); b3.inputs['Emission Strength'].default_value = .35
ta = t.nodes.new('ShaderNodeAttribute'); ta.attribute_name = 'dot'; m2 = t.nodes.new('ShaderNodeMixShader'); t.links.new(ta.outputs['Fac'], m2.inputs[0]); t.links.new(mx.outputs[0], m2.inputs[1]); t.links.new(b3.outputs[0], m2.inputs[2])
me.attributes.new('paint', 'FLOAT', 'POINT').data.foreach_set('value', PNT.astype('f').ravel()); me.update()
BLUE = (.016, .046, .54, 1); b4 = t.nodes.new('ShaderNodeBsdfPrincipled'); b4.inputs['Base Color'].default_value = BLUE; b4.inputs['Roughness'].default_value = .30; b4.inputs['Specular IOR Level'].default_value = .6
tp = t.nodes.new('ShaderNodeAttribute'); tp.attribute_name = 'paint'; m3 = t.nodes.new('ShaderNodeMixShader'); t.links.new(tp.outputs['Fac'], m3.inputs[0]); t.links.new(m2.outputs[0], m3.inputs[1]); t.links.new(b4.outputs[0], m3.inputs[2])
t.links.new(m3.outputs[0], next(n for n in t.nodes if n.type == 'OUTPUT_MATERIAL').inputs[0])
def fine_patch():
    ph, pw = MH.shape; up = lambda q: nd.zoom(q[PY0:PY0 + PH, PX0:PX0 + PW], R4, order=1)
    hz = .006 - np.clip(SDH * 3.0, 0, .46) + .028 * np.exp(-((SDH + .045) / .03) ** 2) + up(THKF(drops)) + .003 * rng.normal(size=MH.shape) * (SDH > .1)
    xs = (PX0 + (np.arange(pw) + .5) / R4 - W / 2) * PX; ys = (H / 2 - PY0 - (np.arange(ph) + .5) / R4) * PX; cx_, cy_ = np.meshgrid(xs, ys)
    pm = bpy.data.meshes.new('fine'); pm.vertices.add(ph * pw); pm.vertices.foreach_set('co', (np.stack([cx_, cy_, hz], -1) * MM).astype('f').ravel())
    I_ = np.arange(ph * pw).reshape(ph, pw); q_ = np.stack([I_[:-1, :-1], I_[1:, :-1], I_[1:, 1:], I_[:-1, 1:]], -1).reshape(-1, 4).astype('i')
    pm.loops.add(q_.size); pm.loops.foreach_set('vertex_index', q_.ravel()); pm.polygons.add(len(q_)); pm.polygons.foreach_set('loop_start', np.arange(0, q_.size, 4, dtype='i')); pm.polygons.foreach_set('use_smooth', np.ones(len(q_), bool)); pm.update()
    yr = PY0 + (np.arange(ph) + .5) / R4; dim = 1 - .48 * np.clip((2350 - yr) / 150, 0, 1)
    pm.attributes.new('alu', 'FLOAT', 'POINT').data.foreach_set('value', (np.clip(SDH / .03 + .8, 0, 1) * dim[:, None]).astype('f').ravel()); pm.attributes.new('dot', 'FLOAT', 'POINT')
    pm.attributes.new('paint', 'FLOAT', 'POINT').data.foreach_set('value', up(PNT).astype('f').ravel()); pm.materials.append(m); pm.update()
    ob = bpy.data.objects.new('fine', pm); sc.collection.objects.link(ob); ob.cycles.use_motion_blur = False
    co[PY0 + 2:PY0 + PH - 2, PX0 + 2:PX0 + PW - 2, 2] = -1.2 * MM; me.vertices.foreach_set('co', co.ravel()); me.update()   # the coarse plate steps out of the way
fine_patch()

''')
src = src.replace("b2.inputs['Roughness'].default_value = .30", "b2.inputs['Roughness'].default_value = float(os.environ.get('RO', .42))").replace("(.010, .011, .014), .36", "(.006, .007, .010), .30")
a_ = "(40, 62), (40, 760)"; assert a_ in src; src = src.replace(a_, "(40, 62), (40, 82), (39, 82.05), (39, 111.95), (40, 112), (40, 760)")   # room for the engraved band
i = src.index("def smooth_tool"); src = src[:i] + '''
E0 = lambda k, d: float(os.environ.get(k, d))
TIP = w3((690 + 254 + 6, 785 + 254 + 4), -.45)
tool3 = lambda f, sh: (TIP, True)
f = 20; chips(f, 0)
g = np.random.default_rng(3)
for i, o in enumerate(SET):   # settled swarf: dense at the cutter, sparse over the plate, none on the lettering
    o.animation_data_clear()
    while True:
        a = g.random() * 6.28; d = 1.2 + 26 * g.random() ** 2.6; x, y = TIP[0] + math.cos(a) * d, TIP[1] + math.sin(a) * d
        if y > TIP[1] - 12: break
    o.location = (x * MM, y * MM, (.15 + .2 * g.random() if i < 150 else -500) * MM); o.scale = (.35 + .6 * g.random() ** 2,) * 3; o.rotation_euler = tuple(g.random(3) * 6)
rig.location = tuple(TIP * MM); spin.rotation_mode = 'XYZ'
for df in (-.5, .5): spin.rotation_euler = (0, 0, -df * 1.6); spin.keyframe_insert('rotation_euler', frame=f + df)
lin(spin)
for o in spin.children: o.cycles.use_motion_blur = True; o.cycles.motion_steps = 4
# maker's mark cut into the spindle, just above the black ring: a full band of the housing with real grooves
tm_ = np.array(Image.open(ROOT + '/public/textures/engrave/spindle-text.png').convert('L')).astype('f') / 255; tm_ = nd.gaussian_filter(tm_, .8); th_, tw_ = tm_.shape
sdt = (nd.distance_transform_edt(tm_ > .5) - nd.distance_transform_edt(tm_ <= .5)) * .05
phi = np.concatenate([(np.arange(tw_) - tw_ / 2 + .5) * .05 / 40, np.linspace(30.1 / 40, 2 * math.pi - 30.1 / 40, 150)]); hz = 112 - (np.arange(th_) + .5) * .05; hz[0] = 112; hz[-1] = 82
rr = np.full((th_, len(phi)), 40., 'f'); rr[:, :tw_] -= np.clip(sdt * 2.4, 0, .34) - .02 * np.exp(-((sdt + .06) / .04) ** 2)
sv_ = np.stack([rr * np.sin(phi), -rr * np.cos(phi), np.repeat(hz[:, None], len(phi), 1)], -1) * MM
nc = len(phi); I_ = np.arange(th_ * nc).reshape(th_, nc); J_ = np.roll(I_, -1, 1); q_ = np.stack([I_[:-1], I_[1:], J_[1:], J_[:-1]], -1).reshape(-1, 4).astype('i')
bm_ = bpy.data.meshes.new('band'); bm_.vertices.add(th_ * nc); bm_.vertices.foreach_set('co', sv_.astype('f').ravel()); bm_.loops.add(q_.size); bm_.loops.foreach_set('vertex_index', q_.ravel()); bm_.polygons.add(len(q_)); bm_.polygons.foreach_set('loop_start', np.arange(0, q_.size, 4, dtype='i')); bm_.polygons.foreach_set('use_smooth', np.ones(len(q_), bool)); bm_.update()
av = np.zeros((th_, nc), 'f'); av[:, :tw_] = np.clip(sdt / .05 + .6, 0, 1); bm_.attributes.new('cut', 'FLOAT', 'POINT').data.foreach_set('value', av.ravel())
mb = M['body'].copy(); tb = mb.node_tree; b0 = next(n for n in tb.nodes if n.type == 'BSDF_PRINCIPLED'); bc = tb.nodes.new('ShaderNodeBsdfPrincipled'); bc.inputs['Base Color'].default_value = (.86, .87, .88, 1); bc.inputs['Metallic'].default_value = 1; bc.inputs['Roughness'].default_value = .45
ca = tb.nodes.new('ShaderNodeAttribute'); ca.attribute_name = 'cut'; cm = tb.nodes.new('ShaderNodeMixShader'); tb.links.new(ca.outputs['Fac'], cm.inputs[0]); tb.links.new(b0.outputs[0], cm.inputs[1]); tb.links.new(bc.outputs[0], cm.inputs[2]); tb.links.new(cm.outputs[0], next(n for n in tb.nodes if n.type == 'OUTPUT_MATERIAL').inputs[0])
bm_.materials.append(mb); bo_ = bpy.data.objects.new('band', bm_); sc.collection.objects.link(bo_); bo_.parent = rig; bo_.cycles.use_motion_blur = False
# tipped-over mini spray can: +z = valve end, +x = where the nozzle sprays (left, onto the logo), +y = up
def soiled(m, lo=.60):   # dried paint specks on the metal
    t = m.node_tree; b = next(n for n in t.nodes if n.type == 'BSDF_PRINCIPLED'); o_ = next(n for n in t.nodes if n.type == 'OUTPUT_MATERIAL'); pb = t.nodes.new('ShaderNodeBsdfPrincipled'); pb.inputs['Base Color'].default_value = BLUE; pb.inputs['Roughness'].default_value = .4
    no = t.nodes.new('ShaderNodeTexNoise'); no.inputs['Scale'].default_value = 330; no.inputs['Detail'].default_value = 6; tc_ = t.nodes.new('ShaderNodeTexCoord'); t.links.new(tc_.outputs['Object'], no.inputs['Vector'])
    mr = t.nodes.new('ShaderNodeMapRange'); mr.inputs[1].default_value = lo; mr.inputs[2].default_value = lo + .02; t.links.new(no.outputs[0], mr.inputs[0]); mm = t.nodes.new('ShaderNodeMixShader'); t.links.new(mr.outputs[0], mm.inputs[0]); t.links.new(b.outputs[0], mm.inputs[1]); t.links.new(pb.outputs[0], mm.inputs[2]); t.links.new(mm.outputs[0], o_.inputs[0]); return m
tin = soiled(mat('tin', (.72, .73, .74), .22, noise=.06, nscale=300)); wht = soiled(mat('wht', (.80, .81, .82), .38, metal=0), .56); blu = mat('blu', BLUE[:3], .3, metal=0)
lab = mat('lab', (1, 1, 1), .27, metal=0); lt = lab.node_tree; li = lt.nodes.new('ShaderNodeTexImage'); li.image = bpy.data.images.load(ROOT + '/public/textures/engrave/can-label.png'); lb = next(n for n in lt.nodes if n.type == 'BSDF_PRINCIPLED'); gm = lt.nodes.new('ShaderNodeMix'); gm.data_type = 'RGBA'; gm.blend_type = 'MULTIPLY'; gm.inputs[0].default_value = 1; gm.inputs[7].default_value = (.50, .50, .52, 1); lt.links.new(li.outputs[0], gm.inputs[6]); lt.links.new(gm.outputs[2], lb.inputs['Base Color']); lb.inputs['Coat Weight'].default_value = .5; lb.inputs['Coat Roughness'].default_value = .12
can = [lathe('cb', [(11, .6), (12.4, 0), (13.1, .4), (13.3, 1), (13.1, 1.7), (12.9, 2.1), (13, 2.3)], tin), lathe('body', [(13, 2.2), (13, 62)], lab, n=160),
  lathe('dome', [(13, 61.9), (13.25, 62.2), (13.35, 62.9), (13.2, 63.6), (12.6, 63.9), (12.1, 64.4), (11, 66.4), (9.4, 68.2), (8.1, 69.0), (7.9, 69.4), (8.3, 69.9), (8.4, 70.6), (8.1, 71.2), (7.5, 71.3), (7.0, 70.7), (6.6, 69.9), (3.4, 69.7), (3.0, 70.6), (2.4, 71.2), (1.6, 71.3), (1.6, 73.4)], tin, n=160),
  lathe('act', [(3.9, 72.6), (4.4, 72.9), (4.5, 73.4), (4.35, 78.6), (4.0, 79.5), (3.3, 79.8), (1.5, 79.5)], wht), lathe('ins', [(.35, -.2), (.45, .5), (1.25, .5), (1.4, .3), (1.4, -1)], blu, n=48)]
can[4].rotation_euler = (0, math.pi / 2, 0); can[4].location = (4.25 * MM, 0, 76.6 * MM)
bm = can[1].data; ul = bm.uv_layers.new(name='uv')
for po in bm.polygons:
    for li_ in po.loop_indices:
        c_ = bm.vertices[bm.loops[li_].vertex_index].co; u_ = (math.atan2(c_.y, c_.x) / (2 * math.pi) + .25) % 1; ul.data[li_].uv = (u_, (c_.z / MM - 2.2) / 59.8)
    us = [ul.data[l].uv[0] for l in po.loop_indices]
    if max(us) - min(us) > .5:
        for l in po.loop_indices:
            if ul.data[l].uv[0] < .5: ul.data[l].uv[0] += 1
from mathutils import Matrix
th = math.radians(E0('CA', 16)); zc = np.array((-math.sin(th), math.cos(th), 0)); xc = np.array((-math.cos(th), -math.sin(th), 0)); yc = np.cross(zc, xc)
SC = E0('CS', .84); org = np.array((E0('CX', 34), E0('CY', -55), 13.35 * SC)) - zc * 76.6 * SC
cr = bpy.data.objects.new('can', None); sc.collection.objects.link(cr); cr.matrix_world = Matrix([[xc[i] * SC, yc[i] * SC, zc[i] * SC, org[i] * MM] for i in range(3)] + [[0, 0, 0, 1]])
for o in can: o.parent = cr
E = lambda k, d: float(os.environ.get(k, d))
az, el, d = E('AZ', 0), E('EL', 44), E('DIST', 640); t_ = np.array((E('TX', 0), E('TY', 39), 0)); a, l = math.radians(az), math.radians(el)
c = t_ + np.array([math.sin(a) * math.cos(l), -math.cos(a) * math.cos(l), math.sin(l)]) * d
co_cam.location = tuple(c * MM); dr = Vector(t_ * MM) - co_cam.location; co_cam.rotation_mode = 'QUATERNION'; co_cam.rotation_quaternion = dr.to_track_quat('-Z', 'Y'); cam.lens = E('LENS', 104); cam.dof.aperture_fstop = E('FS', 26)
cam.dof.focus_distance = float((Vector((0, .035, 0)) - co_cam.location).dot(dr.normalized()))
KEY.location = tuple(np.array((E('KX', -420), E('KY', 480), 520)) * MM); KEY.rotation_euler = (-KEY.location).to_track_quat('-Z', 'Y').to_euler(); KEY.data.energy = E('KE', 9)
mp.inputs['Rotation'].default_value = (0, 0, math.radians(E('HR', 200))); bg.inputs[1].default_value = E('BG', .45)
sc.render.resolution_percentage = round(100 * A.scale); cy.samples = A.spp; sc.frame_set(f); sc.render.filepath = A.out + '/cover.jpg'
PART = os.environ.get('STRIP', '')
if PART: sc.render.use_border = True; sc.render.border_min_x, sc.render.border_max_x = 0, 1; sc.render.border_min_y, sc.render.border_max_y = (0, .31) if PART == 'bottom' else (.60, 1); sc.render.filepath = A.out + f'/strip-{PART}.png'; sc.render.image_settings.file_format = 'PNG'
else: [os.remove(A.out + f'/strip-{q}.png') for q in ('bottom', 'top') if os.path.exists(A.out + f'/strip-{q}.png')]
bpy.ops.render.render(write_still=True)
'''
__file__ = HERE + '/engrave.py'
exec(compile(src, 'cover', 'exec'))

# light grade: black point, soft vignette, a little sharpening; saved without metadata
from PIL import ImageFilter
base = Image.open(A.out + '/cover.jpg').convert('RGB')
for q in ('bottom', 'top'):
    if not os.path.exists(A.out + f'/strip-{q}.png'): continue
    st = Image.open(A.out + f'/strip-{q}.png').convert('RGB').resize(base.size); h_ = base.height; y_ = np.arange(h_) / h_; ma_ = np.clip((y_ - .70) / .025, 0, 1) if q == 'bottom' else np.clip((.385 - y_) / .025, 0, 1)
    base.paste(st, (0, 0), Image.fromarray((ma_ * 255).astype('uint8')[:, None].repeat(base.width, 1)))
a = np.asarray(base).astype(float) / 255; h, w = a.shape[:2]; y, x = np.mgrid[:h, :w]
a = np.clip((a - .025) / .93, 0, 1) ** 1.06 * (1 - .28 * np.clip((((x / w - .5) / .72) ** 2 + ((y / h - .52) / .66) ** 2) - .25, 0, 1))[..., None]
Image.fromarray((np.clip(a, 0, 1) * 255).astype('uint8')).filter(ImageFilter.UnsharpMask(1.6, 55, 2)).save(A.out + '/cover-graded.jpg', quality=95, subsampling=0)
