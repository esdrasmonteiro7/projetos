# Encerramento: IEADTEM · Congregação Filadélfia

Tela final animada em 1920×1080, 60 fps, com 12 segundos.

| Arquivo | Uso |
|---|---|
| `encerramento-ieadtem-filadelfia-CHROMA-VERDE.mp4` | Começa em verde puro (#00FF00). Coloque por cima do final do vídeo e aplique chroma key: CapCut, InShot, OBS, vMix, Premiere etc. |
| `encerramento-ieadtem-filadelfia-TRANSPARENTE.webm` | Mesma animação, já com transparência (VP9 com alfa), para DaVinci Resolve, Kdenlive e afins |

## Linha do tempo
| Tempo | O que acontece |
|---|---|
| 0,0–0,7s | Tela verde: o seu vídeo continua aparecendo |
| 0,7–2,25s | Um ponto de luz dourado vira um anel que se expande e revela o fundo verde-esmeralda escuro, com mais dois fios dourados atrás |
| 1,7–3,8s | O logo da IEADTEM se monta: moldura amarela, faixa e caixa verde, "IEADTEM", pomba entrando em voo, chamas acendendo e "Presença Eterna do Espírito Santo" |
| 3,4–4,6s | Fio dourado com losangos e o logo da Filadélfia, que entra com um brilho dourado passando pelas letras |
| 4,6–11,3s | Partes vivas: reflexos de luz no logo, chamas tremulando, pomba flutuando, poeira dourada, raios de luz e uma pomba gigante em marca d'água à direita |
| 11,3–12,0s | Escurece para preto |

O lado direito fica livre de propósito: dá para usar como espaço para os elementos de tela final do YouTube (inscrever-se, próximo vídeo).

## Dicas de chroma key
- Use o conta-gotas no verde e **mantenha a intensidade baixa** (o verde puro sai por completo já em ~10%).
- O fundo é verde-esmeralda escuro e foi calibrado para não ser removido com intensidade normal. Se a intensidade for exagerada, ele pode começar a sumir.
- Deixe a supressão de verde (spill) desligada ou baixa, para não alterar o dourado nem o amarelo.

## Logo
O logo da IEADTEM foi reconstruído em alta resolução a partir do original (554 px), para ficar nítido em Full HD:
- **Iguais ao original:** posições, cores (#FEF011 e #066530), pomba e chamas.
- **Recompostos com a fonte Inter Display:** os textos, na largura exata dos originais.

## Como renderizar de novo
```bash
python3 -m http.server 8767 &
node render.mjs   # frames/ em PNG com transparência (720 quadros)
ffmpeg -f lavfi -i color=c=0x00FF00:s=1920x1080:r=60:d=12 -framerate 60 -i frames/f_%04d.png \
  -filter_complex "[0][1]overlay=format=auto:shortest=1,format=yuv420p" -c:v libx264 -crf 17 \
  -x264-params aq-mode=3 verde.mp4
```
