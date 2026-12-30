"""Virada 2027 - Filadelfia. Cena 3D (Blender/Cycles): o relogio que vira porta.
uso: python3 relogio3d.py <pasta_saida> <ini> <fim> [passo] [largura] [amostras]
Meia-noite = quadro 300 (30 fps). O laco do 2027 vai do quadro 348 ao 587."""
import bpy, bmesh, math, os, sys, time
from mathutils import Vector, Matrix, Euler
import numpy as np

FPS, MID = 30, 300
FONT = os.environ.get('FONTES', 'fonts')
out, f0, f1 = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
step = int(sys.argv[4]) if len(sys.argv) > 4 else 1
W = int(sys.argv[5]) if len(sys.argv) > 5 else 1600
SPP = int(sys.argv[6]) if len(sys.argv) > 6 else 12
os.makedirs(out, exist_ok=True)

bpy.ops.wm.read_factory_settings(use_empty=True)
S = bpy.context.scene
S.render.fps = FPS
COL = S.collection

# ---------------------------------------------------------------- materiais
def mat(name, base, metal=1.0, rough=.2, emis=None, estr=0., coat=0., aniso=0.):
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*base, 1)
    b.inputs['Metallic'].default_value = metal
    b.inputs['Roughness'].default_value = rough
    if coat: b.inputs['Coat Weight'].default_value = coat; b.inputs['Coat Roughness'].default_value = .04
    if emis:
        b.inputs['Emission Color'].default_value = (*emis, 1)
        b.inputs['Emission Strength'].default_value = estr
    return m

GOLD = mat('ouro', (1.0, .62, .22), 1, .17)
GOLD_S = mat('ouro_acetinado', (.95, .56, .20), 1, .34)
GOLD_R = mat('ouro_romano', (1.0, .66, .28), 1, .30, (1, .6, .22), .10)
STEEL = mat('aco', (.09, .11, .16), 1, .33)
STEEL2 = mat('aco_escuro', (.035, .05, .09), 1, .42)
WALL = mat('parede', (.012, .018, .04), .6, .5)
LUME = (1.0, .80, .48)

def guilloche():
    """laca azul-noite com raios guilhoche gravados"""
    m = mat('mostrador', (.004, .010, .042), .75, .26, coat=1.)
    nt = m.node_tree; N = nt.nodes; L = nt.links
    def math_(op, a=None, b=None, va=None, vb=None):
        n = N.new('ShaderNodeMath'); n.operation = op
        if a: L.new(a, n.inputs[0])
        if b: L.new(b, n.inputs[1])
        if va is not None: n.inputs[0].default_value = va
        if vb is not None: n.inputs[1].default_value = vb
        return n.outputs[0]
    tc = N.new('ShaderNodeTexCoord'); sx = N.new('ShaderNodeSeparateXYZ'); L.new(tc.outputs['Object'], sx.inputs[0])
    x, z = sx.outputs[0], sx.outputs[2]
    r = math_('SQRT', math_('ADD', math_('MULTIPLY', x, x), math_('MULTIPLY', z, z)))
    th = math_('ARCTAN2', z, x)
    wob = math_('MULTIPLY', math_('SINE', math_('MULTIPLY', r, vb=5.2)), vb=2.2)
    ray = math_('SINE', math_('ADD', math_('MULTIPLY', th, vb=84.), wob))
    h = math_('ABSOLUTE', ray)
    bp = N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = .42; bp.inputs['Distance'].default_value = .05
    L.new(h, bp.inputs['Height']); L.new(bp.outputs[0], N['Principled BSDF'].inputs['Normal'])
    return m
DIAL = guilloche()

# ---------------------------------------------------------------- geometria
def link(o, parent=None):
    COL.objects.link(o)
    if parent: o.parent = parent
    return o

def empty(name, loc=(0, 0, 0)):
    e = bpy.data.objects.new(name, None); e.location = loc; return link(e)

def smooth(me, ang=32):
    me.polygons.foreach_set('use_smooth', [True] * len(me.polygons))
    try: me.set_sharp_from_angle(angle=math.radians(ang))
    except Exception: pass

def frombm(bm, name, m, sm=True):
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    if sm: smooth(me)
    me.materials.append(m); return me

def to_mesh(o, name, m):
    dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(o.evaluated_get(dg)); me.name = name
    me.materials.clear(); me.materials.append(m)
    cu = o.data; bpy.data.objects.remove(o); bpy.data.curves.remove(cu)
    smooth(me); return me

FRONT = Matrix.Rotation(math.radians(90), 4, 'X')   # plano XY -> plano XZ olhando para -Y

def text_mesh(s, font, size, extr, bev, off, m, res=10, space=1.):
    cu = bpy.data.curves.new('t', 'FONT'); cu.body = s
    cu.font = bpy.data.fonts.load(os.path.abspath(f'{FONT}/{font}.ttf'), check_existing=True)
    cu.size = size; cu.extrude = extr; cu.bevel_depth = bev; cu.bevel_resolution = 3 if bev > .02 else 1
    cu.offset = off; cu.resolution_u = res; cu.space_character = space; cu.align_x = 'LEFT'
    o = link(bpy.data.objects.new('t', cu)); bpy.context.view_layer.update()
    me = to_mesh(o, 'txt_' + s, m)
    v = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get('co', v); v = v.reshape(-1, 3)
    c = (v.max(0) + v.min(0)) / 2; c[2] = 0
    return me, c, v.max(0) - v.min(0)

def poly_curve(loops, extr, bev, m, name='poly', bres=1):
    cu = bpy.data.curves.new(name, 'CURVE'); cu.dimensions = '2D'; cu.fill_mode = 'BOTH'
    cu.extrude = extr; cu.bevel_depth = bev; cu.bevel_resolution = bres; cu.offset = -bev
    for lp in loops:
        sp = cu.splines.new('POLY'); sp.points.add(len(lp) - 1); sp.use_cyclic_u = True
        for p, (x, y) in zip(sp.points, lp): p.co = (x, y, 0, 1)
    o = link(bpy.data.objects.new(name, cu)); bpy.context.view_layer.update()
    return to_mesh(o, name, m)

def glyphs(txt, font, size, space=1.):
    """contorno exato do texto (shapely), com o 4 fechado"""
    from fontTools.ttLib import TTFont
    from fontTools.pens.recordingPen import DecomposingRecordingPen
    from shapely.geometry import Polygon, box
    from shapely import affinity, unary_union
    F = TTFont(f'{FONT}/{font}.ttf'); gs = F.getGlyphSet(); cm = F.getBestCmap(); upm = F['head'].unitsPerEm; x = 0; res = []
    for ch in txt:
        pen = DecomposingRecordingPen(gs); gs[cm[ord(ch)]].draw(pen); loops = []; cur = []
        for op, a in pen.value:
            if op == 'moveTo': cur = [a[0]]
            elif op == 'lineTo': cur.append(a[0])
            elif op == 'qCurveTo':
                pts = list(a); p0 = cur[-1]
                for i in range(len(pts) - 1):
                    c = pts[i]; e = pts[-1] if i == len(pts) - 2 else ((c[0] + pts[i + 1][0]) / 2, (c[1] + pts[i + 1][1]) / 2)
                    for u in np.linspace(0, 1, 11)[1:]: cur.append(((1-u)**2*p0[0] + 2*u*(1-u)*c[0] + u*u*e[0], (1-u)**2*p0[1] + 2*u*(1-u)*c[1] + u*u*e[1]))
                    p0 = e
            elif op == 'curveTo':
                p0 = cur[-1]; a1, a2, a3 = a
                for u in np.linspace(0, 1, 13)[1:]: cur.append(tuple((1-u)**3*p0[k] + 3*u*(1-u)**2*a1[k] + 3*u*u*(1-u)*a2[k] + u**3*a3[k] for k in (0, 1)))
            elif op in ('closePath', 'endPath'): loops.append(cur)
        g = Polygon()
        for lp in sorted((Polygon(l).buffer(0) for l in loops), key=lambda q: -q.area): g = g.symmetric_difference(lp)
        if ch == '4':                                        # completa a haste ate o topo
            b = g.bounds; h = g.intersection(box(b[0], b[1], b[2], b[1] + .04 * upm)).bounds
            g = g.buffer(upm * .055, join_style='mitre').buffer(-upm * .055, join_style='mitre').union(box(h[0], b[1], h[2], b[3])).buffer(0)
        res.append(affinity.translate(g, x, 0)); x += F['hmtx'][cm[ord(ch)]][0] * space
    g = affinity.scale(unary_union(res), size / upm, size / upm, origin=(0, 0)); x0, y0, x1, y1 = g.bounds
    return affinity.translate(g, -(x0 + x1) / 2, -(y0 + y1) / 2)

def shape_mesh(g, inset, extr, bev, m, name, bres=3):
    """extruda o contorno recuado de `inset`, com quina arredondada"""
    g = g.buffer(-inset, join_style='mitre').simplify(.002); loops = []
    for q in (g.geoms if hasattr(g, 'geoms') else [g]):
        if q.area < .01: continue
        loops += [list(q.exterior.coords)[:-1]] + [list(i.coords)[:-1] for i in q.interiors]
    return poly_curve(loops, extr, bev, m, name, bres)

def circ(r, n=128, a0=0, a1=2 * math.pi, cx=0, cy=0):
    return [(cx + r * math.cos(a0 + (a1 - a0) * i / n), cy + r * math.sin(a0 + (a1 - a0) * i / n)) for i in range(n)]

def gear(r, teeth, thick, m, spokes=6, tooth=.09, hub=.22, rim=.80):
    prof = []
    ri = r * (1 - tooth); da = 2 * math.pi / teeth
    for i in range(teeth):
        a = i * da
        for fr, rr in ((0, ri), (.18, ri), (.30, r), (.62, r), (.74, ri), (.99, ri)):
            prof.append((rr * math.cos(a + fr * da), rr * math.sin(a + fr * da)))
    loops = [prof, circ(r * hub * .42, 48)]
    a_, b_ = r * (hub + .07), r * rim
    for k in range(spokes):                                   # janelas entre os raios
        c0 = 2 * math.pi * k / spokes; w = r * .055
        g0, g1 = w / a_, w / b_
        c1 = c0 + 2 * math.pi / spokes
        o_ = [(b_ * math.cos(t), b_ * math.sin(t)) for t in np.linspace(c0 + g1, c1 - g1, 18)]
        i_ = [(a_ * math.cos(t), a_ * math.sin(t)) for t in np.linspace(c1 - g0, c0 + g0, 8)]
        loops.append(o_ + i_)
    return poly_curve(loops, thick / 2, .035, m, 'engrenagem')

def lathe(profile, m, n=256, flutes=0, name='torno'):
    """perfil [(raio, y, amplitude_canelado)] girado no eixo Y"""
    bm = bmesh.new(); N = flutes * 2 if flutes else n; rows = []
    for j in range(N):
        a = 2 * math.pi * j / N; k = 1 if j % 2 else 0
        rows.append([bm.verts.new(((r + amp * k * .35) * math.cos(a), y - amp * k, (r + amp * k * .35) * math.sin(a))) for r, y, amp in profile])
    for j in range(N):
        A, B = rows[j], rows[(j + 1) % N]
        for i in range(len(profile) - 1): bm.faces.new((A[i], A[i + 1], B[i + 1], B[i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return frombm(bm, name, m, sm=not flutes)

def place(me, M, parent=None, name=None):
    o = bpy.data.objects.new(name or me.name, me); o.matrix_world = M; return link(o, parent)

HX = 5.0
DL, DR = empty('portaE', (-HX, 0, 0)), empty('portaD', (HX, 0, 0))
bpy.context.view_layer.update()

def on_dial(me, M=Matrix()):
    """corta a peca no eixo XII-VI e prende cada metade na sua folha da porta"""
    for side, door in ((-1, DL), (1, DR)):
        bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.transform(bm, matrix=M, verts=bm.verts)
        xs = [v.co.x for v in bm.verts]
        if (side < 0 and min(xs) > -1e-4) or (side > 0 and max(xs) < 1e-4): bm.free(); continue
        if min(xs) < 0 < max(xs):
            g = bm.verts[:] + bm.edges[:] + bm.faces[:]
            r = bmesh.ops.bisect_plane(bm, geom=g, plane_co=(0, 0, 0), plane_no=(1, 0, 0), clear_outer=side < 0, clear_inner=side > 0)
            ed = [e for e in r['geom_cut'] if isinstance(e, bmesh.types.BMEdge)]
            try: bmesh.ops.triangle_fill(bm, use_beauty=True, edges=ed)
            except Exception: pass
        me2 = bpy.data.meshes.new(me.name + ('E' if side < 0 else 'D')); bm.to_mesh(me2); bm.free()
        for mm in me.materials: me2.materials.append(mm)
        o = bpy.data.objects.new(me2.name, me2); link(o, door); o.matrix_parent_inverse = door.matrix_world.inverted()

# --- mostrador
on_dial(lathe([(r, 0, 0) for r in (.001, .35, .7, 1.05, 1.4, 1.75, 2.1, 2.45, 2.8, 3.15, 3.5, 3.85, 4.2, 4.6, 4.98)] + [(4.98, .4, 0)]
              + [(r, .4, 0) for r in (4.5, 4, 3.5, 3, 2.5, 2, 1.5, 1, .5, .001)], DIAL, 192, name='disco'))
on_dial(lathe([(4.02, .02, 0), (4.02, -.10, 0), (4.06, -.14, 0), (4.12, -.14, 0), (4.16, -.10, 0), (4.16, .02, 0)], GOLD, name='aro1'))
on_dial(lathe([(2.72, .02, 0), (2.72, -.12, 0), (2.76, -.16, 0), (2.86, -.16, 0), (2.90, -.12, 0), (2.90, .02, 0)], GOLD, name='aro2'))
on_dial(lathe([(4.16, -.015, 0), (4.17, -.05, 0), (4.93, -.09, 0), (4.95, .02, 0)], STEEL2, name='pista'))
ROM = ['XII', 'I', 'II', 'III', 'IIII', 'V', 'VI', 'VII', 'VIII', 'IX', 'X', 'XI']
for i, s in enumerate(ROM):
    me, c, d = text_mesh(s, 'cinzel', 1.05, .07, .022, -.004, GOLD_R, 8, .92)
    a = -math.radians(30 * i)
    sx = min(1, 1.30 / d[0])
    M = Matrix.Rotation(-a, 4, 'Y') @ Matrix.Translation((0, -.09, 3.45)) @ FRONT @ Matrix.Diagonal((sx, 1.08, 1, 1)) @ Matrix.Translation(-Vector(c))
    on_dial(me, M)

# --- 60 marcas de luz (os segundos)
def bar(w, h, d, m):
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1); bmesh.ops.scale(bm, vec=(w, d, h), verts=bm.verts)
    bmesh.ops.bevel(bm, geom=bm.edges[:], offset=min(w, d) * .22, segments=2, affect='EDGES')
    return frombm(bm, 'marca', m)
LIT = mat('lume_aceso', (.9, .7, .4), 0, .4, LUME, 2.2)
TICKM = {}
for i in range(1, 61):
    big = i % 5 == 0
    if i <= 50: m = LIT
    else: m = TICKM[i] = mat(f'lume{i}', (.10, .09, .08), 0, .4, LUME, 0.)
    M = Matrix.Rotation(math.radians(6 * i), 4, 'Y') @ Matrix.Translation((0, -.10, 4.55))
    on_dial(bar(.17 if big else .075, .56 if big else .34, .10, m), M)
    if big: on_dial(bar(.27, .66, .06, GOLD), M @ Matrix.Translation((0, .025, 0)))

# --- moldura fixa: o batente da porta
place(lathe([(5.02, .55, 0), (5.02, -.10, 0), (5.06, -.16, 0), (5.16, -.20, 0), (5.20, -.22, 0)], GOLD, name='labio'), Matrix())
place(lathe([(5.20, -.20, .0), (5.24, -.26, .10), (5.60, -.10, .10), (5.72, .06, .0)], GOLD, flutes=132, name='canelado'), Matrix())
place(lathe([(5.70, .10, 0), (5.74, .02, 0), (5.84, .0, 0), (5.88, .10, 0)], GOLD, name='filete'), Matrix())
place(lathe([(5.86, .12, 0), (5.95, .06, 0), (6.75, .06, 0), (6.85, .16, 0), (6.85, .6, 0)], STEEL, name='flange'), Matrix())
place(lathe([(6.72, .10, 0), (6.74, -.02, 0), (6.82, -.02, 0), (6.86, .10, 0)], GOLD_S, name='filete2'), Matrix())
# gravacao no anel de aco, letra por letra
GRAV = 'CONGREGAÇÃO FILADÉLFIA * ABENÇOADA POR DEUS * ' * 2
from fontTools.ttLib import TTFont as _TT
_f = _TT(f'{FONT}/cinzel.ttf'); _cm = _f.getBestCmap(); HC = .50; RT = 6.31
adv = [(1.15 if ch == '*' else .55 if ch == ' ' else _f['hmtx'][_cm[ord(ch)]][0] / _f['head'].unitsPerEm + .10) for ch in GRAV]
tot = sum(adv); acc = 0; cache = {}
for ch, w_ in zip(GRAV, adv):
    th = 2 * math.pi * (acc + w_ / 2) / tot - math.radians(118); acc += w_
    if ch == ' ': continue
    R_ = Matrix.Rotation(th, 4, 'Y')
    if ch == '*':
        bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=20, v_segments=12, radius=.13)
        place(frombm(bm, 'rebite', GOLD), R_ @ Matrix.Translation((0, .05, RT))); continue
    if ch not in cache: cache[ch] = text_mesh(ch, 'cinzel', HC, .03, .008, 0, GOLD, 5)
    me, c, d = cache[ch]; base = text_mesh('H', 'cinzel', HC, .03, .008, 0, GOLD, 5)[1] if '_b' not in cache else cache['_b']; cache['_b'] = base
    place(me.copy(), R_ @ Matrix.Translation((0, .035, RT)) @ FRONT @ Matrix.Translation((-c[0], -base[1], 0)))
place(lathe([(5.3, 3.5, 0), (5.3, 3.2, 0)] + [(r, 3.2, 0) for r in (7, 9, 12, 15, 19, 24, 30, 38)], WALL, 128, name='parede'), Matrix())

def join(obs, name):
    """junta as pecas fixas numa malha so (bem mais rapido no ray tracing)"""
    bpy.ops.object.select_all(action='DESELECT')
    for o in obs: o.select_set(True)
    bpy.context.view_layer.objects.active = obs[0]; bpy.ops.object.join(); obs[0].name = name; return obs[0]
bpy.context.view_layer.update()
join([o for o in bpy.data.objects if o.type == 'MESH' and o.parent == DL], 'folhaE')
join([o for o in bpy.data.objects if o.type == 'MESH' and o.parent == DR], 'folhaD')
join([o for o in bpy.data.objects if o.type == 'MESH' and o.parent is None], 'batente')

# --- engrenagens gigantes atras
GEARS = []
for (x, z, y, r, t, m, sp, sgn) in [(-9.3, 1.9, 1.5, 4.3, 44, STEEL, 6, 1), (9.6, -1.6, 1.5, 4.6, 48, STEEL, 7, -1),
        (-8.0, -4.9, .75, 2.05, 24, GOLD_S, 5, -1), (7.9, 5.0, .75, 1.95, 22, GOLD_S, 5, 1), (-13.6, -3.6, 2.3, 4.4, 46, STEEL2, 6, -1),
        (14.2, 4.0, 2.3, 4.4, 46, STEEL2, 6, 1), (11.2, -7.0, .7, 2.4, 28, GOLD_S, 6, 1), (-10.6, 7.6, .7, 2.3, 26, GOLD_S, 6, -1), (0, 9.6, 1.9, 3.6, 40, STEEL, 6, 1), (0, -9.8, 1.9, 3.8, 42, STEEL, 6, -1)]:
    e = empty('eixo', (x, y, z)); g = bpy.data.objects.new('eng', gear(r, t, .42, m, sp)); link(g, e); g.rotation_euler = (math.radians(90), 0, 0)
    h = bpy.data.objects.new('cubo', lathe([(.001, -.42, 0), (r * .10, -.42, 0), (r * .13, -.34, 0), (r * .15, -.1, 0), (r * .15, .1, 0)], GOLD if m is not GOLD_S else STEEL, 64)); link(h, e)
    GEARS.append((e, sgn * 2 * math.pi / t))

# --- ponteiros
def hand(pts, th, m): return poly_curve([pts], th / 2, .018, m, 'ponteiro')
def hand_obj(pts, y, th, m, lume=None):
    e = empty('p', (0, y, 0)); o = bpy.data.objects.new('p', hand(pts, th, m)); link(o, e); o.rotation_euler = (math.radians(90), 0, 0)
    if lume:
        o2 = bpy.data.objects.new('pl', poly_curve([lume], .01, 0, LIT, 'pl')); link(o2, e); o2.rotation_euler = (math.radians(90), 0, 0); o2.location = (0, -th / 2 - .012, 0)
    return e
HH = hand_obj([(-.13, -.7), (.13, -.7), (.30, 1.7), (0, 3.15), (-.30, 1.7)], -.30, .09, GOLD, [(-.05, 1.0), (.05, 1.0), (.13, 1.75), (0, 2.6), (-.13, 1.75)])
HM = hand_obj([(-.10, -.9), (.10, -.9), (.20, 2.6), (0, 4.45), (-.20, 2.6)], -.46, .08, GOLD, [(-.035, 1.3), (.035, 1.3), (.085, 2.65), (0, 3.9), (-.085, 2.65)])
HS = hand_obj([(-.16, -1.5), (.16, -1.5), (.085, 0), (.060, 4.88), (-.060, 4.88), (-.085, 0)], -.60, .06, GOLD, [(-.045, 1.2), (.045, 1.2), (.040, 4.75), (-.040, 4.75)])

# --- numeros da contagem: moldura de ouro + face de luz
FACE = mat('face', (.9, .75, .5), 0, .35, LUME, 1.4)
NUM = {}
for n in range(10, 0, -1):
    sz = 5.05 if n == 10 else 6.0
    e = empty(f'n{n}', (0, -1.7, 0))
    G = glyphs(str(n), 'archivo_black100', sz, .93)
    for (ex, bv, of, m, yy) in ((.40, .085, 0, GOLD, 0), (.012, 0, .165, FACE, -.487)):
        o = bpy.data.objects.new(f'num{n}', shape_mesh(G, of, ex, bv, m, f'num{n}')); link(o, e)
        o.matrix_basis = Matrix.Translation((0, yy, 0)) @ FRONT
    NUM[n] = e

# --- 2027
Y27 = 24.
E27 = empty('e27', (0, Y27, 0))
G27 = mat('ouro27', (1.0, .64, .25), 1, .20)
F27 = mat('face27', (1.0, .72, .34), 1, .30, (1.0, .70, .34), .10)
G = glyphs('2027', 'archivo_xblack', 5.6, 1.02); W27 = G.bounds[2] - G.bounds[0]
for (ex, bv, of, m, yy) in ((.95, .17, 0, G27, 0), (.02, .02, .30, F27, -1.12)):
    o = bpy.data.objects.new('2027', shape_mesh(G, of, ex, bv, m, '2027', 4)); link(o, E27); o.matrix_basis = Matrix.Translation((0, yy, 0)) @ FRONT
print('largura 2027', W27)

# --- onda de luz no mostrador a cada batida
RING = mat('onda', (0, 0, 0), 0, .5, LUME, 0.)
bm = bmesh.new(); N_ = 160
for i in range(N_):
    a, b = 2 * math.pi * i / N_, 2 * math.pi * (i + 1) / N_
    bm.faces.new([bm.verts.new((r * math.cos(t), 0, r * math.sin(t))) for r, t in ((.985, a), (1, a), (1, b), (.985, b))])
WAVE = place(frombm(bm, 'onda', RING), Matrix.Translation((0, -.22, 0)))

# ---------------------------------------------------------------- luzes
def area(name, loc, tgt, sx, sy, col, en, cam=False):
    l = bpy.data.lights.new(name, 'AREA'); l.shape = 'RECTANGLE'; l.size = sx; l.size_y = sy; l.color = col; l.energy = en
    o = link(bpy.data.objects.new(name, l)); o.location = loc
    o.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); o.visible_camera = cam; return o
KEY = area('key', (-10, -15, 13), (0, 0, 0), 9, 5, (1, .86, .68), 1900)
COOL = area('cool', (17, -9, 3), (0, 0, 0), 1.6, 16, (.34, .52, 1), 1250)
COOL2 = area('cool2', (-18, -6, -5), (0, 0, 0), 1.4, 14, (.26, .44, 1), 900)
LOW = area('low', (2, -13, -13), (0, 0, 0), 12, 1.6, (1, .66, .36), 900)
SWP = empty('varredura', (0, -10.5, 0)); sw = area('faixa', (0, 0, 9), (0, 10.5, 0), 1.1, 9, (1, .93, .82), 1000); sw.parent = SWP
FL = bpy.data.lights.new('pulso', 'POINT'); FL.color = (1, .82, .55); FL.shadow_soft_size = 1.2; FLO = link(bpy.data.objects.new('pulso', FL)); FLO.location = (0, -7.5, 0)
DOOR = area('luz_da_porta', (0, 7, 0), (0, 0, 0), 9, 9, (1, .80, .50), 0)
DOOR.data.shape = 'DISK'
# luzes proprias do 2027 (depois da porta)
K27 = area('k27', (-9, Y27 - 17, 11), (0, Y27, 0), 11, 5, (1, .90, .74), 0)
T27 = area('t27', (0, Y27 + 4, 15), (0, Y27, 0), 20, 4, (1, .82, .55), 0)
R27 = area('r27', (16, Y27 - 8, 0), (0, Y27, 0), 2.5, 12, (1, .62, .32), 0)
B27 = area('b27', (0, Y27 - 10, -12), (0, Y27, 0), 16, 3, (.42, .56, 1), 0)
SW27 = empty('sw27', (0, Y27 - 15, 0)); s27 = area('faixa27', (0, 0, 3), (0, 15, -3), .8, 13, (1, .96, .88), 0); s27.parent = SW27
w = bpy.data.worlds.new('w'); S.world = w; w.use_nodes = True
w.node_tree.nodes['Background'].inputs[0].default_value = (.012, .022, .06, 1); w.node_tree.nodes['Background'].inputs[1].default_value = .55

# ---------------------------------------------------------------- animacao
def ss(a, b, t): t = min(1, max(0, (t - a) / (b - a))); return t * t * (3 - 2 * t)
def quint(t): t = min(1, max(0, t)); return 1 - (1 - t) ** 5
def spring(dt, w=52., z=.34):
    """resposta de um mecanismo: salta, passa um pouco e assenta"""
    if dt <= 0: return 0.
    wd = w * math.sqrt(1 - z * z); return 1 - math.exp(-z * w * dt) * (math.cos(wd * dt) + z / math.sqrt(1 - z * z) * math.sin(wd * dt))
def beat(t): k = int(math.floor(t + 1e-6)); return k, t - k
def pulse(t, tau=.16):
    if t < 0 or t >= 10: return 0.
    k, d = beat(t); return math.exp(-d / tau)

def key(o, path, f, v):
    setattr(o, path, v); o.keyframe_insert(path, frame=f)

# (azimute, elevacao, distancia, alvo x, alvo z, giro) por segundo; a camera salta na batida
CAM = [(0, 0, 21.4, 0, 0, 0), (-27, -13, 15.2, -.75, .45, -3), (25, 12, 14.4, -.15, .45, 3.5), (-9, -26, 13.8, -.55, .60, -2),
       (30, 3, 13.6, -.35, .45, 3), (-21, 20, 14.0, -.45, .35, -4), (20, -18, 13.0, -.25, .50, 3), (-14, 3, 13.0, -.15, .25, -3),
       (10, -5, 12.2, 0, .2, 1.5), (0, 0, 11.4, 0, 0, 0)]
def cam_state(t):
    if t < 10:
        k, d = beat(t); a = np.array(CAM[k], float); p = np.array(CAM[k - 1], float) if k else a.copy()
        if k:                                               # fim da deriva do plano anterior
            p = p + drift(k - 1, 1.0)
        e = 1 - math.exp(-d / .075) * (1 + d / .075) if k else 1
        v = p + (a - p) * e + drift(k, d) * (ss(0, .35, d) if k else 1)
        if k: v[2] += .55 * math.exp(-d / .09) * math.sin(d * 46)     # tranco da batida
        if k == 9: v[2] -= 2.6 * ss(.55, 1.0, d) ** 2
        return v
    return None
def drift(k, d):
    s = 1 if k % 2 else -1
    return np.array([s * 3.6 * d, -1.2 * s * d, -.75 * d if k else -1.6 * d, 0, 0, .7 * s * d])

cam = bpy.data.cameras.new('cam'); C = link(bpy.data.objects.new('cam', cam)); S.camera = C
cam.lens = 40; cam.sensor_width = 36; cam.clip_end = 300
cam.dof.use_dof = True; cam.dof.aperture_fstop = 1.1
C.rotation_mode = 'QUATERNION'
CAM_END = Y27 - W27 / .74 / (2 * math.tan(math.atan(18 / 40)))
T_END = 11.6
prevq = [None]
def pose_cam(f):
    t = f / FPS
    if t < 10:
        az, el, dist, tx, tz, roll = cam_state(t)
        a, e = math.radians(az), math.radians(el)
        tg = Vector((tx, -1.75, tz)); p = tg + Vector((math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e))) * dist
        q = (tg - p).to_track_quat('-Z', 'Y') @ Euler((0, 0, math.radians(roll))).to_quaternion(); foc = dist - .4
    else:
        d = t - 10; y0 = -10.1; y = y0 - 2.6 * math.sin(min(1, d / .30) * math.pi / 2)
        y = y + (CAM_END - y) * (lambda u: u * u * u * (u * (6 * u - 15) + 10))(min(1, max(0, (d - .10) / 1.5))) ** .80
        sh = .16 * math.exp(-d / .16)
        p = Vector((sh * math.sin(d * 91), y, sh * math.sin(d * 77 + 1))); q = Vector((0, 1, 0)).to_track_quat('-Z', 'Y') @ Euler((0, 0, sh * .12 * math.sin(d * 60))).to_quaternion(); foc = max(2, Y27 - 1 - y)
    if prevq[0] and prevq[0].dot(q) < 0: q.negate()
    prevq[0] = q.copy()
    key(C, 'location', f, p); C.rotation_quaternion = q; C.keyframe_insert('rotation_quaternion', frame=f)
    cam.dof.focus_distance = foc; cam.dof.keyframe_insert('focus_distance', frame=f)
    return math.radians(cam_state(t)[0]) if t < 10 else 0

def estr(m, f, v):
    i = m.node_tree.nodes['Principled BSDF'].inputs['Emission Strength']; i.default_value = v; i.keyframe_insert('default_value', frame=f)
def energy(o, f, v): d = o.data if hasattr(o, 'data') and o.data else o; d.energy = v; d.keyframe_insert('energy', frame=f)

def bake(f):
    t = f / FPS; k, d = beat(min(t, 10.0)); az = pose_cam(f)
    # ponteiros
    sec = 50 + (0 if k == 0 else (k - 1) + spring(d)) if t < 10 else 60
    hide = f >= MID + 1
    for h, a in ((HS, sec * 6), (HM, (59 + sec / 60) * 6), (HH, (11 + (59 + sec / 60) / 60) * 30)):
        key(h, 'rotation_euler', f, (0, math.radians(a), 0)); key(h, 'scale', f, (0, 0, 0) if hide else (1, 1, 1))
    # engrenagens
    st = (k - 1 + spring(d, 40, .45) if k else 0) + (1.2 * max(0, t - 10))
    for e, s in GEARS: key(e, 'rotation_euler', f, (0, s * (st + .12 * t), 0))
    # numeros
    for n, e in NUM.items():
        T = 10 - n; dt = t - T
        vis = -1.001 / 30 <= dt < 1 - .999 / 30
        r = 0.
        if dt < 0: r = -math.pi / 2
        elif dt < .5: r = -math.pi / 2 * (1 - spring(dt + 1 / 30, 34, .42)) if n < 10 else 0
        if dt > 1 - 4 / 30: r = math.pi / 2 * min(1, (dt - (1 - 4 / 30)) * 10) ** 2
        if n == 1 and dt > .6: r = 0; vis = dt < 1 - .9 / 30          # implode no ultimo quadro
        pop = math.exp(-max(0, dt) / .13) if n < 10 else .5 * math.exp(-max(0, dt) / .13)
        sc = 1 + .10 * pop
        if n == 1: sc *= 1 - .10 * ss(.55, 1., dt)
        key(e, 'rotation_euler', f, (0, 0, r + az * .55)); key(e, 'scale', f, (sc,) * 3 if vis else (0, 0, 0)); key(e, 'location', f, (0, -1.7 - .7 * pop, 0))
    hot = ss(6.9, 9.9, t)
    estr(FACE, f, .95 + 3.2 * pulse(t, .15) + 1.2 * hot)
    for i, m in TICKM.items(): dt = t - (i - 50); estr(m, f, 0 if dt < 0 else 2.2 + 14 * math.exp(-dt / .2))
    # onda
    u = 1 - math.exp(-d / .22); key(WAVE, 'scale', f, (.5 + 4.6 * u,) * 3 if t < 10 else (0, 0, 0)); estr(RING, f, 5.5 * math.exp(-d / .14) if t < 10 else 0)
    # luzes do relogio
    alive = 1 if t < 10 else math.exp(-(t - 10) / .5)
    energy(FL, f, 1500 * pulse(t, .13) * (1 + hot))
    energy(KEY, f, 1900 * (.80 + .45 * pulse(t, .25)) * alive)
    key(SWP, 'rotation_euler', f, (0, math.radians(-40 + 42 * t + 26 * (k - 1 + spring(d, 22, .8) if k else 0)), 0))
    # porta
    gap = .016 * spring(t - 7) + .028 * spring(t - 8) + .050 * spring(t - 9) + .10 * ss(9.5, 10, t) ** 2
    op = (1 - (1 - min(1, max(0, (t - 10) / 1.30))) ** 3.2) * math.radians(112)
    for o, s in ((DL, -1), (DR, 1)):
        key(o, 'location', f, (s * (HX + gap + .5 * ss(10, 10.4, t)), 0, 0)); key(o, 'rotation_euler', f, (0, 0, s * op))
    leak = (.10 * spring(t - 7) + .25 * spring(t - 8) + .5 * spring(t - 9) + 1.5 * ss(9.5, 10, t) ** 2)
    energy(DOOR, f, 900 * leak if t < 10 else 17000 * math.exp(-(t - 10) / .45) + 3200)
    # 2027
    on = 1 if t >= 10 else 0; ph = 2 * math.pi * (t - T_END) / 8
    key(E27, 'scale', f, (1, 1, 1) if f >= MID else (0, 0, 0)); key(E27, 'rotation_euler', f, (math.radians(1.8 * math.sin(ph + 1.1)), 0, math.radians(9 * math.sin(ph))))
    fl = 1 + 3.2 * math.exp(-max(0, t - 10) / .4)
    for o, v in ((K27, 5200), (T27, 5200), (R27, 2300), (B27, 1500)): energy(o, f, on * v * fl)
    energy(s27, f, on * 2600 * fl); key(SW27, 'rotation_euler', f, (0, ph, 0)); 

lo, hi = max(0, f0 - 2), f1 + 2
t0 = time.time()
for f2 in range(lo * 2, hi * 2 + 1): bake(f2 / 2)
def fcurves():
    for a in bpy.data.actions:
        for l in a.layers:
            for s in l.strips:
                for cb in s.channelbags: yield from cb.fcurves
for fc in fcurves():
    n = len(fc.keyframe_points); fc.keyframe_points.foreach_set('interpolation', [1] * n) if False else [setattr(kp, 'interpolation', 'LINEAR') for kp in fc.keyframe_points]
print('animacao', time.time() - t0)

# ---------------------------------------------------------------- render
R = S.render; R.engine = 'CYCLES'; c = S.cycles
R.resolution_x = W; R.resolution_y = W * 9 // 16; R.film_transparent = True
c.device = 'CPU'; c.samples = SPP; c.use_adaptive_sampling = False
c.use_denoising = True; c.denoiser = 'OPENIMAGEDENOISE'; c.denoising_input_passes = 'RGB_ALBEDO_NORMAL'; c.denoising_prefilter = 'FAST'
c.max_bounces = 4; c.glossy_bounces = 4; c.diffuse_bounces = 1; c.transmission_bounces = 0; c.sample_clamp_indirect = 6; c.blur_glossy = .6
c.caustics_reflective = False; c.caustics_refractive = False; c.use_light_tree = True
for m in bpy.data.materials: m.cycles.emission_sampling = 'NONE'
R.use_motion_blur = True; R.motion_blur_shutter = .5; R.motion_blur_position = 'CENTER'
R.use_persistent_data = True; c.debug_use_spatial_splits = True
R.image_settings.file_format = 'OPEN_EXR'; R.image_settings.color_mode = 'RGBA'; R.image_settings.color_depth = '16'; R.image_settings.exr_codec = 'DWAA'
S.view_settings.view_transform = 'Standard'
for f in range(f0, f1 + 1, step):
    p = f'{out}/{f:04d}.exr'
    if os.path.exists(p): continue
    S.frame_set(f); c.seed = f
    # depois que a camera atravessa a porta, o relogio sai de cena
    R.filepath = p + '.tmp.exr'; t0 = time.time(); bpy.ops.render.render(write_still=True); os.replace(p + '.tmp.exr', p); print(f'QUADRO {f} {time.time()-t0:.1f}s', flush=True)
