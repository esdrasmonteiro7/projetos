"""gera os TTF a partir dos pacotes npm @fontsource-variable/{archivo,cinzel,newsreader} (npm pack + tar em npm/<nome>/)"""
import glob, os
from fontTools.ttLib import TTFont
from fontTools.varLib import instancer
os.makedirs('fonts', exist_ok=True)
for out, pac, arq, ax in (('archivo_xblack', 'archivo', 'standard', dict(wght=900, wdth=125)), ('archivo_black100', 'archivo', 'standard', dict(wght=900, wdth=100)),
                          ('archivo_xbold', 'archivo', 'standard', dict(wght=700, wdth=125)), ('archivo_xmed', 'archivo', 'standard', dict(wght=500, wdth=118)),
                          ('cinzel', 'cinzel', 'wght', dict(wght=800)), ('news_v', 'newsreader', 'standard', dict(wght=560, opsz=60))):
    f = TTFont(glob.glob(f'npm/*{pac}*/package/files/{pac}-latin-{arq}-normal.woff2')[0]); f.flavor = None
    instancer.instantiateVariableFont(f, ax).save(f'fonts/{out}.ttf')
