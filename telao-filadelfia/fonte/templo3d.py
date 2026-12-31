"""A fachada do logo da Filadelfia em 3D: as janelas acendem e a porta se abre (Blender/Cycles).
uso: python3 templo3d.py <pasta> <ini> <fim> [passo] [largura] [amostras]     30 fps, 0 a 239"""
from geo3d import *
from shapely.geometry import Polygon, box
from shapely import unary_union
out, f0, f1 = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]); step = int(sys.argv[4]) if len(sys.argv) > 4 else 1
W = int(sys.argv[5]) if len(sys.argv) > 5 else 1600; SPP = int(sys.argv[6]) if len(sys.argv) > 6 else 4
os.makedirs(out, exist_ok=True); FPS = 30
IVORY = mat('traco', (.93, .92, .86), 0, .34, (1, .98, .9), .30, coat=.5)
BODY = mat('corpo', (.0, .125, .050), .25, .34, coat=.6)
DOORM = mat('folha', (.0, .16, .065), .2, .32, coat=.7)
GOLD = mat('ouro', (1.0, .70, .16), 1, .22)
FLOOR = mat('chao', (.0, .040, .017), .2, .16, coat=.8)
WARM = (1.0, .80, .36)
L = logo_shape(0, 704, 10.0); x0, y0, x1, y1 = L.bounds; Z = -y0                       # pe da fachada em z = 0
polys = list(L.geoms) if hasattr(L, 'geoms') else [L]
full = unary_union([Polygon(p.exterior) for p in polys]).buffer(.03).buffer(-.03)
vaos = [Polygon(r) for p in polys for r in p.interiors]
vaos = [v for v in vaos if v.area > .05]
if os.environ.get('VER'): print('pecas', len(polys), 'vaos', [[round(float(q), 2) for q in v.bounds] + [round(v.area, 2)] for v in vaos])
cx = (x0 + x1) / 2
jan = [v for v in vaos if v.area < 1.6 and (v.bounds[3] - v.bounds[1]) < 1.5 and .7 < (v.bounds[2] - v.bounds[0]) / (v.bounds[3] - v.bounds[1]) < 1.5]
porta = min((v for v in vaos if v not in jan and v.bounds[1] < y0 + 1.0 and abs(v.centroid.x - cx) < .8), key=lambda v: v.bounds[2] - v.bounds[0])
pb = porta.bounds; pb = (pb[0], y0, pb[2], pb[3])
UP = lambda y=0: Matrix.Translation((0, y, Z)) @ FRONT
place(shape_mesh(L, 0, .16, .035, IVORY, 'traco', 3), UP(-.14))
corpo = full.difference(box(*pb))
for j in jan: corpo = corpo.difference(j)
place(shape_mesh(corpo, 0, .9, .02, BODY, 'corpo', 1), UP(.95))
def painel(b, y, m, n):
    bm = bmesh.new(); bm.faces.new([bm.verts.new(p) for p in ((b[0], y, b[1] + Z), (b[2], y, b[1] + Z), (b[2], y, b[3] + Z), (b[0], y, b[3] + Z))]); return place(frombm(bm, n, m, sm=False), Matrix())
JM = []
for i, j in enumerate(sorted(jan, key=lambda v: (round(-v.centroid.y), v.centroid.x))):
    m = mat(f'jan{i}', (.10, .12, .08), 0, .3, WARM, 0.); painel(j.buffer(.05, join_style='mitre').bounds, .45, m, 'jan'); JM.append(m)
    b = j.bounds; c = ((b[0] + b[2]) / 2, (b[1] + b[3]) / 2)
    for r in (box(c[0] - .025, b[1], c[0] + .025, b[3]), box(b[0], c[1] - .025, b[2], c[1] + .025)): place(shape_mesh(r, 0, .03, .008, IVORY, 'pinazio', 1), UP(.30))
LUZ = mat('luz', (1, .9, .7), 0, .5, (1, .86, .52), 0.); painel((pb[0] - .4, pb[1], pb[2] + .4, pb[3] + .4), 2.4, LUZ, 'luz')
mw = (pb[0] + pb[2]) / 2; LV = []
for s, xa in ((1, pb[0]), (-1, pb[2])):                                               # folhas que abrem para dentro
    e = bpy.data.objects.new('dobradica', None); e.location = (xa, .12, 0); link(e); w = (pb[2] - pb[0]) / 2 - .012; h = pb[3] - pb[1]
    q = box(0, 0, w, h - .02) if s > 0 else box(-w, 0, 0, h - .02); o = bpy.data.objects.new('folha', shape_mesh(q, 0, .06, .015, DOORM, 'folha', 1)); link(o, e); o.matrix_basis = Matrix.Translation((0, 0, .02)) @ FRONT
    for k in (0, 1):
        a = .12; q2 = box(*((a, .15 + k * h * .5, w - a, h * .5 - .1 + k * h * .46) if s > 0 else (-w + a, .15 + k * h * .5, -a, h * .5 - .1 + k * h * .46))); q3 = q2.difference(q2.buffer(-.035, join_style='mitre'))
        o = bpy.data.objects.new('friso', shape_mesh(q3, 0, .02, .008, GOLD, 'friso', 1)); link(o, e); o.matrix_basis = Matrix.Translation((0, -.085, .02)) @ FRONT
    LV.append((e, s))
bm = bmesh.new(); bm.faces.new([bm.verts.new(p) for p in ((-60, -60, 0), (60, -60, 0), (60, 60, 0), (-60, 60, 0))]); place(frombm(bm, 'chao', FLOOR, sm=False), Matrix())
for i, (z, d) in enumerate(((.0, 1.5), (.14, 1.0), (.28, .5))):                         # degraus
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1); bmesh.ops.scale(bm, vec=(pb[2] - pb[0] + .6 + d * 1.2, d, .14), verts=bm.verts); bmesh.ops.bevel(bm, geom=bm.edges[:], offset=.02, segments=2, affect='EDGES')
PAR = mat('fundo', (.0, .060, .026), 0, .9)
bm = bmesh.new(); bm.faces.new([bm.verts.new(p) for p in ((-70, 26, -2), (70, 26, -2), (70, 26, 50), (-70, 26, 50))]); place(frombm(bm, 'fundo', PAR, sm=False), Matrix())

def area(loc, tgt, sx, sy, col, en, cam=False):
    l = bpy.data.lights.new('l', 'AREA'); l.shape = 'RECTANGLE'; l.size = sx; l.size_y = sy; l.color = col; l.energy = en
    o = link(bpy.data.objects.new('l', l)); o.location = loc; o.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); o.visible_camera = cam; return o
area((-11, -14, 13), (0, 0, 4), 8, 5, (1, .95, .84), 1500); area((14, -7, 8), (0, 0, 4), 1.6, 12, (.7, 1, .82), 900); area((0, 9, 15), (0, 0, 5), 16, 2, (.8, 1, .86), 1600)
halo = area((0, 14, 5), (0, 26, 6), 14, 9, (.10, 1, .42), 2200)
pc = ((pb[0] + pb[2]) / 2, (pb[3] - pb[1]) / 2)
JORRO = area((pc[0], 2.2, pc[1]), (pc[0], -8, pc[1] * .3), pb[2] - pb[0], pb[3] - pb[1], (1, .82, .46), 0)
w = bpy.data.worlds.new('w'); S.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.01, .05, .025, 1); w.node_tree.nodes['Background'].inputs[1].default_value = .5
cam = bpy.data.cameras.new('cam'); C = link(bpy.data.objects.new('cam', cam)); S.camera = C; cam.lens = 38; cam.sensor_width = 36
ss = lambda a, b, t: (lambda u: u * u * u * (u * (6 * u - 15) + 10))(min(1, max(0, (t - a) / (b - a))))
def bake(f):
    t = f / FPS
    k = ss(-1.6, 9.6, t); az = math.radians(-34 + 25 * k); d = 24.5 - 5.0 * k; tg = Vector((-3.55 + .15 * k, 0, 4.0)); el = math.radians(5 + 2.0 * k)
    p = tg + Vector((math.sin(az) * math.cos(el), -math.cos(az) * math.cos(el), math.sin(el))) * d
    C.location = p; C.rotation_mode = 'QUATERNION'; C.rotation_quaternion = (tg - p).to_track_quat('-Z', 'Y')
    for i, m in enumerate(JM): m.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value = 3.4 * ss(.35 + i * .22, .75 + i * .22, t)
    op = ss(1.9, 4.4, t)
    for e, s in LV: e.rotation_euler = (0, 0, s * math.radians(104) * op)
    LUZ.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value = 14 * ss(1.5, 3.6, t); JORRO.data.energy = 11000 * ss(1.9, 4.2, t)
PORTA = os.environ.get('PORTA')                                                       # quadro fechado na porta, com a esquerda livre para texto
R = S.render; R.engine = 'CYCLES'; c = S.cycles; R.resolution_x = W; R.resolution_y = W * 9 // 16; c.device = 'CPU'; c.samples = SPP; c.use_denoising = True; c.denoiser = 'OPENIMAGEDENOISE'; c.denoising_input_passes = 'RGB_ALBEDO_NORMAL'; c.denoising_prefilter = 'FAST'; c.use_adaptive_sampling = False
c.max_bounces = 4; c.glossy_bounces = 3; c.diffuse_bounces = 2; c.sample_clamp_indirect = 5; c.sample_clamp_direct = 30; c.caustics_reflective = False; c.caustics_refractive = False; c.use_light_tree = True; R.use_persistent_data = True
R.image_settings.file_format = 'OPEN_EXR'; R.image_settings.color_mode = 'RGB'; R.image_settings.color_depth = '16'; R.image_settings.exr_codec = 'DWAA'; S.view_settings.view_transform = 'Standard'
for f in range(f0, f1 + 1, step):
    p = f'{os.path.abspath(out)}/{f:04d}.exr'
    if os.path.exists(p): continue
    bake(f)
    if PORTA:
        tg = Vector((-5.7, 0, 3.55)); q = tg + Vector((math.sin(math.radians(-9)), -math.cos(math.radians(-9)), .09)) * 17; C.location = q; C.rotation_quaternion = (tg - q).to_track_quat('-Z', 'Y')
    c.seed = f; R.filepath = p + '.tmp.exr'; t0 = time.time(); bpy.ops.render.render(write_still=True); os.replace(p + '.tmp.exr', p); print(f'QUADRO {f} {time.time() - t0:.1f}s', flush=True)
