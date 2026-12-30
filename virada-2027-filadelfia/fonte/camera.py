"""exporta a matriz da camera a cada meio quadro: python3 camera.py cam.npy"""
import os, sys
src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'relogio3d.py')).read()
src = src[:src.index('# ---------------------------------------------------------------- render')]
saida = sys.argv[1]; sys.argv = ['relogio3d.py', '/tmp', '0', '352']
exec(src + "\nnp.save(saida, np.array([(S.frame_set(int(k // 2), subframe=(k % 2) * .5), np.array(C.matrix_world))[1] for k in range(700)], np.float32))")
