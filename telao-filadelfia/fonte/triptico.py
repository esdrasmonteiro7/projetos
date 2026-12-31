"""tres videos em pe lado a lado, com cor corrigida e tremor reduzido, para os slides da retrospectiva.
uso: triptico.py <pasta com raw/> <saida> [slides...]     usa grade.py do video de Natal (natal-jesus-profecia-video/fonte)"""
import sys, os, subprocess
from concurrent.futures import ThreadPoolExecutor
import grade
B, OUT = sys.argv[1], sys.argv[2]; T = f'{B}/tr'; os.makedirs(T, exist_ok=True); os.makedirs(OUT, exist_ok=True)
PW, PH, DUR, X = 636, 1080, 9.4, .45
# painel = [(clipe, inicio, zoom, centro x, centro y, exposicao extra), ...] + hora da troca
P = dict(
 casa=[([('8781', .1, 1.25, .5, .72, -.15), ('8866', 28., 1.12, .5, .6, -.2)], 5.0), ([('8866', 10.4, 1.10, .5, .75, -.15), ('8807', .8, 1.35, .45, .55, -.2)], 5.6), ([('8791', .6, 1.12, .5, .8, -.2), ('8808', 2.2, 1.35, .5, .55, -.2)], 4.6)],
 louvor=[([('8786', 3.6, 1.12, .5, .6, -.15), ('8864', 12.2, 1.12, .5, .75, -.15)], 5.0), ([('8783', .1, 1.15, .5, .85, -.15), ('8787', 3.0, 1.12, .5, .7, -.15)], 4.0), ([('8864', 16.6, 1.15, .5, .8, -.15), ('8841', 28., 1.12, .5, .7, 0)], 4.8)],
 palavra=[([('8806', 8.6, 1.12, .55, .7, -.15), ('8797', .1, 1.25, .5, .7, -.1)], 5.2), ([('8801', .3, 1.15, .5, .7, -.2), ('8806', 15.2, 1.12, .5, .7, -.15)], 4.8), ([('8803', .05, 1.02, .5, .8, -.1), ('8808', 5.2, 1.12, .5, .7, -.2)], 2.55)],
 profetas=[([('8819', 9.0, 1.08, .5, .6, 0), ('8814', 1.2, 1.35, .55, .62, -.1)], 5.0), ([('8817', 12.8, 1.08, .5, .6, 0), ('8828', 10.6, 1.18, .5, .72, 0)], 5.6), ([('8820', 9.6, 1.08, .6, .5, 0), ('8822', 6.4, 1.10, .5, .6, 0)], 4.05)],
 nasceu=[([('8840', 11.2, 1.12, .5, .6, 0), ('8843', 12.6, 1.12, .5, .6, 0)], 5.0), ([('8843', 17.4, 1.08, .4, .6, 0), ('8842', 22.8, 1.40, .5, .5, 0)], 5.6), ([('8839', 2.6, 1.10, .5, .7, 0), ('8840', 62.8, 1.08, .5, .5, 0)], 4.5)],
 adorar=[([('8853', 12.6, 1.10, .45, .6, 0), ('8861', 3.8, 1.18, .5, .7, 0)], 5.0), ([('8859', 30.2, 1.10, .55, .6, 0), ('8846', 5.6, 1.10, .5, .6, 0)], 5.6), ([('8846', .4, 1.10, .6, .6, 0), ('8859', 34., 1.20, .5, .7, 0)], 4.4)])
def run(c): r = subprocess.run(c, capture_output=True, text=True); assert r.returncode == 0, r.stderr[-900:]
def cena(j):
    n, k, i, (cl, t, z, cx, cy, ev), d = j; o = f'{T}/{n}_{k}{i}'; src = f'{B}/raw/{cl}.mov'
    if os.path.exists(o + '.mkv'): return
    g, _ = grade.auto(src, [t + .3, t + d * .5, t + d - .4]); g['ev'] += ev; grade.cube(o + '.cube', n=33, **g)
    w = round(PW * z / 2) * 2; h = round(w * 16 / 9 / 2) * 2; ini = ['ffmpeg', '-y', '-v', 'error', '-ss', f'{t}', '-t', f'{d}', '-i', src]
    q = o + '.tmp.mkv'
    run(ini + ['-an', '-vf', f'fps=30,hqdn3d=1.2:1:3:3,scale={w}:{h}:in_color_matrix=bt2020nc:flags=lanczos,format=gbrp16le,lut3d={o}.cube:interp=tetrahedral,scale=out_color_matrix=bt709:out_range=tv,format=yuv420p,setsar=1,vidstabdetect=shakiness=6:accuracy=9:result={o}.trf', '-c:v', 'libx264', '-preset', 'ultrafast', '-crf', '8', q])
    run(['ffmpeg', '-y', '-v', 'error', '-i', q, '-vf', f'vidstabtransform=input={o}.trf:smoothing=20:optzoom=0:zoom=4:interpol=bicubic,unsharp=5:5:.35,crop={PW}:{PH}:{int((w-PW)*cx)}:{int((h-PH)*cy)}', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '11', o + '.mkv']); os.remove(q)
def monta(n):
    e, f = [], []
    for k, (cs, tr) in enumerate(P[n]):
        e += ['-i', f'{T}/{n}_{k}0.mkv', '-i', f'{T}/{n}_{k}1.mkv']; m = ('slideup', 'slidedown', 'slideup')[k]
        f.append(f'[{2*k}:v]settb=1/30,setpts=PTS-STARTPTS[a{k}];[{2*k+1}:v]settb=1/30,setpts=PTS-STARTPTS[b{k}];[a{k}][b{k}]xfade=transition={m}:duration={X}:offset={tr},pad={PW + (6 if k < 2 else 0)}:{PH}:0:0:0xfef011[p{k}]')
    run(['ffmpeg', '-y', '-v', 'error', *e, '-filter_complex', ';'.join(f) + ';[p0][p1][p2]hstack=3,format=yuv420p[v]', '-map', '[v]', '-t', str(DUR), '-r', '30', '-c:v', 'libx264', '-preset', 'medium', '-crf', '22', '-maxrate', '6M', '-bufsize', '9M', '-profile:v', 'high', '-level', '4.1', '-g', '30', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-movflags', '+faststart', f'{OUT}/{n}.mp4']); print(n, os.path.getsize(f'{OUT}/{n}.mp4') >> 10, 'KB', flush=True)
N = sys.argv[3:] or list(P); J = [(n, k, i, c, (tr + X + .1) if i == 0 else DUR - tr + .1) for n in N for k, (cs, tr) in enumerate(P[n]) for i, c in enumerate(cs)]
import json
I = json.load(open(f'{B}/info.json'))
for n, k, i, c, d in J:
    if c[1] + d > I[c[0]][0]: print('CURTO', n, k, i, c[0], round(c[1] + d - I[c[0]][0], 2), 's a menos')
if os.environ.get('SO_VER'): sys.exit()
with ThreadPoolExecutor(4) as e: list(e.map(cena, J))
for n in N: monta(n)
