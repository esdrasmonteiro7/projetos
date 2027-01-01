# Flyer Feliz 2027 – versão azul e dourado (3D)

Cenário em Blender (leque de lâminas azuis, "2027" em ouro, faixa de cetim, medalhões), pessoa e fotos montadas em Python, texto em HTML. As fotos ficam fora do repositório, que é público.

Arquivos que precisam estar nesta pasta: `foto2.png` (retrato 864x1152 com transparência), `am1.jpg` e `am2.jpg` (fotos dos parceiros).

    pip install bpy numpy pillow opencv-python-headless fonttools brotli
    npm i @fontsource/anton @fontsource-variable/archivo
    python3 -c "from fontTools.ttLib import TTFont as T;f=T('node_modules/@fontsource/anton/files/anton-latin-400-normal.woff2');f.flavor=None;f.save('anton.ttf')"
    python3 pessoa.py && python3 medalhoes.py
    for f in feed story; do
      python3 cena.py $f fundo 1620 40 h_${f}_f.png
      python3 cena.py $f aro 1620 48 h_${f}_a.png
      python3 cena.py $f frente 1620 128 h_${f}_b.png
      python3 comp.py $f 2 c_$f.png h
    done
    node exporta.js 2 feed story

Teste rápido: largura 540 e 16 amostras, com prefixo `t_`. A posição dos medalhões está em `cena.py` (`med`) e em `comp.py` (`MED`): mudar nos dois.
