# Flyer Feliz 2027 – Esdras Monteiro

Feed 1080x1350 e Stories 1080x1920, exportados em 2x. A foto e os PNGs ficam fora do repositório, que é público.

1. Salvar a foto original (1450x2576) como `foto.jpg` e gerar o enquadramento:
   `python3 -c "from PIL import Image;Image.open('foto.jpg').convert('RGB').crop((150,620,950,1620)).save('c1.png')"`
2. `npm i @imgly/background-removal-node @fontsource-variable/archivo @fontsource-variable/league-gothic`
3. `pip install numpy scipy pillow pymatting opencv-python-headless`
4. `node recorte.mjs c1 && python3 contorno.py && python3 luz.py`
5. `node exporta.js 2` gera `feed.png` e `story.png`

Textos, cores e posições ficam em `flyer.html` (variáveis no `:root`). O ajuste do cisco entre rosto e celular em `luz.py` só vale para esta foto.
