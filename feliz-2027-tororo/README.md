# Feliz 2027: mensagem de Ano Novo do Tororó (vídeo vertical, 32,4 s)

Código da edição: 1080x1920, 60 fps. O vídeo gravado, a logo, a vinheta, os quadros, os balões renderizados e o áudio não estão aqui de propósito, porque este repositório é público.

## Roteiro

| Tempo | O que acontece |
|---|---|
| 0,0 a 3,4 s | Tela de bloqueio na beira do rio: contagem 3, 2, 1, o relógio vira 00:00, fogos, chega a notificação |
| 3,4 a 5,7 s | A notificação abre no vídeo; a logo aparece colada na parede |
| 5,7 a 7,7 s | Manacapuru: rio, casas e barco regional |
| 8,2 a 10,1 s | O calendário arranca o dia 31 de dezembro |
| 10,1 a 12,0 s | "Feliz 2027" em balões metalizados; a virada da música cai em 10,78 s |
| 12,0 a 14,2 s | Corações e estrelas |
| 14,2 a 16,3 s | A estrela e as casas que se acendem |
| 16,4 a 20,2 s | Os 12 meses e "bênção", colados na parede |
| 20,2 a 21,8 s | Amanhecer e a família |
| 22,0 a 25,8 s | Joinha, fogos e a foto final com a logo |
| 25,8 a 32,4 s | Vinheta oficial, inteira |

## Pastas

- `stage/`: a página que desenha cada quadro a partir do tempo `t` (`window.seek(t)`). `main.js` tem a linha do tempo e as legendas (`CAPS`, no tempo da gravação); `world.js` tem o rio, os fogos, o confete e os balões.
- `b3/`: `mesh.py` transforma número, coração e estrela em malha de balão; `bal.py` renderiza cada um em 33 ângulos no Blender; `world.py` modela o barco e as casas.
- `work/`: `wall.py` rastreia a parede para colar os textos, `face.py` acompanha o rosto, `mus.py` compõe a trilha (128 BPM, ré maior), `mix.py` junta voz, música e efeitos, `pecas.py` separa a logo, `render.js` gera os quadros.

## Como refazer

1. Quadros da gravação em `stage/f` (convertidos de HDR para SDR) e da vinheta em `stage/v`.
2. `mesh.py` e `bal.py` para cada balão, `world.py` para o cenário, depois `conv.py`.
3. `face.py`, `wall.py`, `mus.py` e `mix.py`.
4. Servidor local em `stage/` na porta 8125, `node render.js 0 4` até `3 4`, `avg.py` e o ffmpeg.

Precisa de `bpy` (Blender em Python), `fluidsynth` com a FluidR3 GM, Playwright, e das fontes Poppins e Inter Display em `stage/a/`.

Para outro ano, trocar os números em `mesh.py`, as datas na abertura e `CAPS`.
