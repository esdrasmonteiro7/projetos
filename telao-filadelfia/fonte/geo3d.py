"""Pecas comuns das cenas 3D: materiais, texto, torno e o contorno do logo.  env FONTES e LOGO (filadelfia.png, com transparencia)"""
import bpy, bmesh, math, os, sys, time
from mathutils import Vector, Matrix
import numpy as np, cv2
FONT, LOGO = os.environ.get('FONTES', 'fonts'), os.environ.get('LOGO', 'filadelfia.png')
bpy.ops.wm.read_factory_settings(use_empty=True)
S = bpy.context.scene; COL = S.collection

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

def guilloche():
    """laca verde da igreja com raios guilhoche gravados"""
    m = mat('mostrador', (.0, .20, .075), .35, .30, coat=1.)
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


def bar(w, h, d, m):
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1); bmesh.ops.scale(bm, vec=(w, d, h), verts=bm.verts)
    bmesh.ops.bevel(bm, geom=bm.edges[:], offset=min(w, d) * .22, segments=2, affect='EDGES')
    return frombm(bm, 'marca', m)

def logo_shape(y0, y1, width):
    """contorno do logo tirado da transparencia do PNG, centralizado, com `width` de largura"""
    from shapely.geometry import Polygon
    from shapely import affinity, unary_union
    a = cv2.imread(LOGO, cv2.IMREAD_UNCHANGED)[y0:y1, :, 3]; k = 3
    a = cv2.GaussianBlur(cv2.resize(a, None, fx=k, fy=k, interpolation=cv2.INTER_CUBIC), (0, 0), 1.6)
    cs, hi = cv2.findContours((a > 127).astype(np.uint8), cv2.RETR_CCOMP, cv2.CHAIN_APPROX_NONE); g = Polygon()
    for c in sorted((c for c in cs if len(c) > 30), key=lambda c: -cv2.contourArea(c)): g = g.symmetric_difference(Polygon(c[:, 0].astype(float)).buffer(0))
    x0, b0, x1, b1 = g.bounds; s = width / (x1 - x0)
    g = affinity.translate(g, -(x0 + x1) / 2, -(b0 + b1) / 2); return affinity.scale(g, s, -s, origin=(0, 0)).simplify(.004)

