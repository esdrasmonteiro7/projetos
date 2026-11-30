# Lower third: Paulo Monteiro, Pastor da Congregação Filadélfia

Lower third animado em 1920×1080, 60 fps, com 9 segundos (entrada, cerca de 6s parado e saída).

| Arquivo | Uso |
|---|---|
| `lower-third-paulo-monteiro-CHROMA-VERDE.mp4` | Fundo verde puro (#00FF00) para chroma key: CapCut, InShot, OBS, vMix etc. |
| `lower-third-paulo-monteiro-TRANSPARENTE.mov` | Já com transparência (QuickTime Animation). Para Premiere, Final Cut, DaVinci e After Effects, sem precisar de chroma key |

## Dicas de chroma key
- Escolha o verde do fundo com o conta-gotas e ajuste a intensidade (perto de 15–20%).
- **Deixe a supressão de verde (spill/despill) desligada ou bem baixa.** Ela puxa o dourado para o laranja.
- O grafismo não usa nenhum tom de verde, então o recorte não "come" partes do desenho.

## Animação
1. O selo (pomba e chamas da IEADTEM) gira e cresce, e o anel dourado se desenha em volta.
2. A placa escura abre por trás do selo, com uma borda dourada guiando o movimento.
3. "Paulo Monteiro" sobe letra por letra, com a serifa Playfair Display.
4. O fio dourado e a faixa "PASTOR DA CONGREGAÇÃO FILADÉLFIA" entram.
5. O logo da Filadélfia surge depois de um fio dourado vertical.
6. Enquanto fica parado, há reflexos de luz passando pela placa e pela faixa, o anel dourado com brilho girando, a pomba flutuando e as chamas tremulando.
7. Na saída, a animação inverte: os textos saem, as placas se recolhem e o selo sai girando.

## Como renderizar de novo
```bash
npm i @fontsource/playfair-display@5.3.0   # fonte (já copiada em fonts/)
python3 -m http.server 8766 &
node render.mjs                             # gera frames/ em PNG com transparência
ffmpeg -f lavfi -i color=c=0x00FF00:s=1920x1080:r=60:d=9 -framerate 60 -i frames/f_%04d.png \
  -filter_complex "[0][1]overlay=format=auto:shortest=1,format=yuv420p" -c:v libx264 -crf 12 verde.mp4
ffmpeg -framerate 60 -i frames/f_%04d.png -c:v qtrle -pix_fmt argb transparente.mov
```
Para trocar o nome ou o cargo, edite `NAME` e `SUB` no começo de `lt.js`. A largura das placas se ajusta sozinha.
