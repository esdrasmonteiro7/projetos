"""Mostrador 3D do relogio da Filadelfia (Blender/Cycles), nas cores da igreja.
uso: python3 mostrador3d.py <pasta> <peca> [pixels] [amostras]   peca: base | aceso | hora | minuto | segundo
Camera de frente e fundo transparente: a pagina gira os ponteiros por cima com a hora real."""
from geo3d import *
out, PECA = sys.argv[1], sys.argv[2]
PX = int(sys.argv[3]) if len(sys.argv) > 3 else 700
SPP = int(sys.argv[4]) if len(sys.argv) > 4 else 16
os.makedirs(out, exist_ok=True)
GOLD = mat('ouro', (1.0, .70, .16), 1, .18)
GOLD_R = mat('ouro_claro', (1.0, .80, .28), .7, .32, (1, .80, .22), .40)
WHITE = mat('esmalte_branco', (.95, .95, .90), 0, .30, (1, 1, .92), .42)
RIM = mat('aro_verde', (.0, .105, .042), .35, .34)
TRACK = mat('pista', (.0, .060, .022), .3, .42)
AMAR = mat('amarelo', (1.0, .80, .01), 0, .30, (1, .82, .02), .55, coat=.6)
LUME = (1.0, .84, .10)
OFF = mat('marca_apagada', (.30, .36, .28), 0, .4)
ON = mat('marca_acesa', (1, .85, .1), 0, .4, LUME, 5.)
DIAL = guilloche()

base = PECA in ('base', 'aceso')
if base:
    place(lathe([(r, 0, 0) for r in np.linspace(.001, 4.98, 16)], DIAL, 192, name='disco'), Matrix())
    place(lathe([(4.10, .02, 0), (4.10, -.10, 0), (4.13, -.13, 0), (4.17, -.13, 0), (4.20, -.10, 0), (4.20, .02, 0)], GOLD, name='aro1'), Matrix())
    place(lathe([(4.20, -.015, 0), (4.21, -.05, 0), (4.96, -.09, 0), (4.98, .02, 0)], TRACK, name='pista'), Matrix())
    for i, s in enumerate(['XII', 'I', 'II', 'III', 'IIII', 'V', 'VI', 'VII', 'VIII', 'IX', 'X', 'XI']):
        me, c, d = text_mesh(s, 'cinzel', 1.08, .06, .020, .012, WHITE, 8, .92); sx = min(1, 1.34 / d[0])
        place(me, Matrix.Rotation(math.radians(30 * i), 4, 'Y') @ Matrix.Translation((0, -.09, 3.42)) @ FRONT @ Matrix.Diagonal((sx, 1.06, 1, 1)) @ Matrix.Translation(-Vector(c)))
    place(shape_mesh(logo_shape(0, 712, 2.05), 0, .035, .008, WHITE, 'templo', 2), Matrix.Translation((0, -.05, 1.62)) @ FRONT)
    for i in range(60):
        big = i % 5 == 0; M = Matrix.Rotation(math.radians(6 * i), 4, 'Y') @ Matrix.Translation((0, -.10, 4.58))
        place(bar(.17 if big else .075, .50 if big else .30, .10, ON if PECA == 'aceso' else OFF), M)
    place(lathe([(5.00, .55, 0), (5.00, -.10, 0), (5.05, -.17, 0), (5.16, -.21, 0), (5.20, -.22, 0)], GOLD, name='labio'), Matrix())
    place(lathe([(5.20, -.20, .0), (5.24, -.26, .10), (5.58, -.10, .10), (5.70, .06, .0)], GOLD, flutes=132, name='canelado'), Matrix())
    place(lathe([(5.68, .10, 0), (5.72, .02, 0), (5.82, .0, 0), (5.86, .10, 0)], GOLD, name='filete'), Matrix())
    place(lathe([(5.84, .12, 0), (5.93, .06, 0), (6.72, .06, 0), (6.80, .16, 0), (6.80, .6, 0)], RIM, name='flange'), Matrix())
    place(lathe([(6.68, .10, 0), (6.71, -.06, 0), (6.80, -.08, 0), (6.88, -.02, 0), (6.92, .12, 0), (6.92, .5, 0)], GOLD_R, name='borda'), Matrix())
    from fontTools.ttLib import TTFont as _TT
    TX = 'CONGREGAÇÃO FILADÉLFIA * PRESENÇA ETERNA DO ESPÍRITO SANTO * '
    f_ = _TT(f'{FONT}/cinzel.ttf'); cm_ = f_.getBestCmap(); HC = .52; RT = 6.32; cache = {}
    adv = [(1.5 if ch == '*' else .62 if ch == ' ' else f_['hmtx'][cm_[ord(ch)]][0] / f_['head'].unitsPerEm + .16) for ch in TX]
    tot = sum(adv); cx = sum(adv[:22]) / 2; acc = 0; by = text_mesh('H', 'cinzel', HC, .03, .008, 0, GOLD, 5)[1][1]
    for ch, w_ in zip(TX, adv):
        th = 2 * math.pi * (acc + w_ / 2 - cx) / tot; acc += w_
        if ch == ' ': continue
        R_ = Matrix.Rotation(th, 4, 'Y')
        if ch == '*':
            bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=24, v_segments=14, radius=.12); place(frombm(bm, 'rebite', WHITE), R_ @ Matrix.Translation((0, .05, RT))); continue
        if ch not in cache: cache[ch] = text_mesh(ch, 'cinzel', HC, .03, .010, .004, GOLD_R, 6)
        me, c, d = cache[ch]; place(me.copy(), R_ @ Matrix.Translation((0, .035, RT)) @ FRONT @ Matrix.Translation((-c[0], -by, 0)))
else:
    def hand(pts, y, th, m, inset=None, m2=None):
        from shapely.geometry import Polygon
        g = Polygon(pts); place(shape_mesh(g, 0, th / 2, .022, m, 'p', 3), Matrix.Translation((0, y, 0)) @ FRONT)
        if inset: place(shape_mesh(g, inset, .012, .006, m2, 'p2', 2), Matrix.Translation((0, y - th / 2 - .014, 0)) @ FRONT)
    disc = lambda r, y, h, m: place(lathe([(.001, y - h, 0), (r * .82, y - h, 0), (r, y - h * .6, 0), (r, y, 0)], m, 96, name='eixo'), Matrix())
    if PECA == 'hora': hand([(-.12, -.75), (.12, -.75), (.29, 1.35), (0, 2.66), (-.29, 1.35)], -.30, .09, GOLD, .050, AMAR); disc(.36, -.30, .10, GOLD)
    if PECA == 'minuto': hand([(-.09, -.95), (.09, -.95), (.225, 2.4), (0, 4.14), (-.225, 2.4)], -.46, .08, GOLD, .040, AMAR); disc(.30, -.46, .10, GOLD)
    if PECA == 'segundo':
        hand([(-.10, -1.45), (.10, -1.45), (.055, -.2), (.036, 4.86), (-.036, 4.86), (-.055, -.2)], -.60, .06, WHITE); disc(.20, -.60, .12, WHITE); disc(.09, -.70, .06, AMAR)

def area(loc, sx, sy, col, en):
    l = bpy.data.lights.new('l', 'AREA'); l.shape = 'RECTANGLE'; l.size = sx; l.size_y = sy; l.color = col; l.energy = en
    o = link(bpy.data.objects.new('l', l)); o.location = loc; o.rotation_euler = (-Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); return o
area((-11, -15, 14), 10, 6, (1, .95, .85), 2600)
area((15, -10, 6), 2, 16, (.75, 1, .85), 1100)
area((-16, -7, -6), 1.6, 14, (.7, 1, .8), 700)
area((2, -13, -14), 13, 2, (1, .86, .5), 1100)
w = bpy.data.worlds.new('w'); S.world = w; w.use_nodes = True
w.node_tree.nodes['Background'].inputs[0].default_value = (.05, .09, .06, 1); w.node_tree.nodes['Background'].inputs[1].default_value = .6

cam = bpy.data.cameras.new('cam'); C = link(bpy.data.objects.new('cam', cam)); S.camera = C
C.location = (0, -60, 0); C.rotation_euler = (math.radians(90), 0, 0); cam.type = 'ORTHO'; cam.ortho_scale = 14.0; cam.clip_end = 300
R = S.render; R.engine = 'CYCLES'; c = S.cycles; R.resolution_x = R.resolution_y = PX; R.film_transparent = True
c.device = 'CPU'; c.samples = SPP; c.use_denoising = True; c.denoiser = 'OPENIMAGEDENOISE'; c.denoising_input_passes = 'RGB_ALBEDO_NORMAL'
c.max_bounces = 5; c.glossy_bounces = 5; c.diffuse_bounces = 2; c.sample_clamp_indirect = 6; c.caustics_reflective = False; c.caustics_refractive = False
R.image_settings.file_format = 'PNG'; R.image_settings.color_mode = 'RGBA'; R.image_settings.color_depth = '16'
S.view_settings.view_transform = 'AgX'; S.view_settings.look = 'AgX - Medium High Contrast'; S.view_settings.exposure = .55
R.filepath = f'{os.path.abspath(out)}/{PECA}.png'; t0 = time.time(); bpy.ops.render.render(write_still=True); print('PRONTO', PECA, round(time.time() - t0, 1), 's')
