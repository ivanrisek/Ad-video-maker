"""Engraved cover plate: the scene of engrave.py (spindle, table, materials, light) with the CNC.Quote artwork cut into the plate.
python blender/cover.py --hdr machine_shop_01.hdr --out DIR [--scale 1] [--spp 64]   (first: node scripts/cover-mask.cjs)"""
import os, re
HERE = os.path.dirname(os.path.abspath(__file__)); src = open(HERE + '/engrave.py').read()
def swap(a, b, new):
    global src
    i = src.index(a); j = src.index(b, i); src = src[:i] + new + src[j:]
swap("mask = np.array(Image.open", "# ───────── scene", '''W, H = 1700, 3400; K = 2
im = np.array(Image.open(ROOT + '/public/textures/engrave/cover-mask.png').convert('L')).astype('f') / 255
lg = Image.open(ROOT + '/public/textures/engrave/mask.png').convert('L').crop((150, 475, 1898, 1100)).resize((590, 278), 3)   # RISEK logo as traced for the film
im[2250:] = 0; im[2372:2650, 555:1145] = np.clip(np.array(lg).astype('f') / 255 * 1.15, 0, 1)
dot = np.array(Image.open(ROOT + '/public/textures/engrave/cover-dot.png').convert('L')).astype('f') / 255
sm = nd.zoom(im, K, order=1); sm[:2250 * K] = nd.gaussian_filter(sm[:2250 * K], 1.0)
sd = nd.distance_transform_edt(sm > .5) - nd.distance_transform_edt(sm <= .5)
fine = np.zeros(sm.shape, 'f'); fine[2250 * K:] = 1   # shallow, crisp cut for the small logo
prof = np.where(fine > 0, .3 * np.clip((sd + 1) / 2, 0, 1), np.clip((sd + 1) / 3.5, 0, 1)); burr = np.exp(-((sd + 3.0) / 1.8) ** 2) * (.6 + .8 * nd.gaussian_filter(rng.normal(size=sm.shape), 3) * 6)
scal = np.sin(sd * .8) * .5 + nd.gaussian_filter(rng.normal(size=sm.shape), 1.2) * 1.2
''')
swap("def cut_state(s):", "box('plate'", '''z = (-.45 + .007 * scal) * prof + .03 * burr * (sd < 0) * (1 - fine)
co[..., 2] = z[::K, ::K] * MM; me.vertices.foreach_set('co', co.ravel())
me.attributes['alu'].data.foreach_set('value', np.where(fine > 0, np.clip((sd + .6) / 1.4, 0, 1), np.clip((sd + 2.2) / 2, 0, 1))[::K, ::K].astype('f').ravel())
me.attributes.new('dot', 'FLOAT', 'POINT').data.foreach_set('value', np.clip(nd.maximum_filter(dot, 5) * (sd[::K, ::K] > 1.5), 0, 1).astype('f').ravel()); me.update()
b3 = t.nodes.new('ShaderNodeBsdfPrincipled'); b3.inputs['Base Color'].default_value = (.03, .50, .72, 1); b3.inputs['Roughness'].default_value = .22; b3.inputs['Emission Color'].default_value = (.03, .50, .72, 1); b3.inputs['Emission Strength'].default_value = .35
ta = t.nodes.new('ShaderNodeAttribute'); ta.attribute_name = 'dot'; m2 = t.nodes.new('ShaderNodeMixShader'); t.links.new(ta.outputs['Fac'], m2.inputs[0]); t.links.new(mx.outputs[0], m2.inputs[1]); t.links.new(b3.outputs[0], m2.inputs[2])
t.links.new(m2.outputs[0], next(n for n in t.nodes if n.type == 'OUTPUT_MATERIAL').inputs[0])

''')
src = src.replace("b2.inputs['Roughness'].default_value = .30", "b2.inputs['Roughness'].default_value = float(os.environ.get('RO', .42))").replace("(.010, .011, .014), .36", "(.006, .007, .010), .30")
i = src.index("def smooth_tool"); src = src[:i] + '''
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
E = lambda k, d: float(os.environ.get(k, d))
az, el, d = E('AZ', 0), E('EL', 44), E('DIST', 640); t_ = np.array((E('TX', 0), E('TY', 39), 0)); a, l = math.radians(az), math.radians(el)
c = t_ + np.array([math.sin(a) * math.cos(l), -math.cos(a) * math.cos(l), math.sin(l)]) * d
co_cam.location = tuple(c * MM); dr = Vector(t_ * MM) - co_cam.location; co_cam.rotation_mode = 'QUATERNION'; co_cam.rotation_quaternion = dr.to_track_quat('-Z', 'Y'); cam.lens = E('LENS', 104); cam.dof.aperture_fstop = E('FS', 26)
cam.dof.focus_distance = float((Vector((0, .035, 0)) - co_cam.location).dot(dr.normalized()))
KEY.location = tuple(np.array((E('KX', -420), E('KY', 480), 520)) * MM); KEY.rotation_euler = (-KEY.location).to_track_quat('-Z', 'Y').to_euler(); KEY.data.energy = E('KE', 9)
mp.inputs['Rotation'].default_value = (0, 0, math.radians(E('HR', 200))); bg.inputs[1].default_value = E('BG', .45)
sc.render.resolution_percentage = round(100 * A.scale); cy.samples = A.spp; sc.frame_set(f); sc.render.filepath = A.out + '/cover.jpg'
if E('STRIP', 0): sc.render.use_border = True; sc.render.border_min_x, sc.render.border_max_x, sc.render.border_min_y, sc.render.border_max_y = 0, 1, 0, .16; sc.render.filepath = A.out + '/strip.png'; sc.render.image_settings.file_format = 'PNG'   # only the maker logo
bpy.ops.render.render(write_still=True)
'''
__file__ = HERE + '/engrave.py'
exec(compile(src, 'cover', 'exec'))

# light grade: black point, soft vignette, a little sharpening; saved without metadata
from PIL import ImageFilter
base = Image.open(A.out + '/cover.jpg').convert('RGB')
if E('STRIP', 0):
    st = Image.open(A.out + '/strip.png').convert('RGB'); y0 = round(base.height * .86); base.paste(st.crop((0, y0, base.width, base.height)), (0, y0))
a = np.asarray(base).astype(float) / 255; h, w = a.shape[:2]; y, x = np.mgrid[:h, :w]
a = np.clip((a - .025) / .93, 0, 1) ** 1.06 * (1 - .28 * np.clip((((x / w - .5) / .72) ** 2 + ((y / h - .52) / .66) ** 2) - .25, 0, 1))[..., None]
Image.fromarray((np.clip(a, 0, 1) * 255).astype('uint8')).filter(ImageFilter.UnsharpMask(1.6, 55, 2)).save(A.out + '/cover-graded.jpg', quality=95, subsampling=0)
