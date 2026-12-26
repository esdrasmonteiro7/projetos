# JESUS, a Profecia da Salvação: vídeo da cantata (25/12/2026)

Código da edição do vídeo vertical (1080x1920, 30 fps, 1:45). O vídeo, a capa e a trilha não estão aqui de propósito: este repositório é público.

## Como refazer

Os scripts usam uma pasta de trabalho fixa (variável `B` no topo de cada arquivo) com `raw/` (os 73 clipes do Drive) e `wav/` (o áudio de cada clipe em 48 kHz).

1. `prep.py`: correção de cor (HLG para Rec.709), estabilização e recorte de pessoas de cada plano. O recorte pede o modelo MODNet em `eng/modnet.onnx`.
2. `clock.py`, `clock2.py` e `lights.py`: retoques (relógio digital do fundo e a hora em que as luzes acendem).
3. `audio.py`: hinos, falas, orquestra e efeitos, já mixados em `mus/master.wav`.
4. `final.sh` e `mux.sh`: render em quatro partes e arquivo final com o áudio. `scene.py still 12.5` gera um quadro só, para conferir.

A lista de cortes, com o tempo de cada plano e o clipe de origem, fica em `edl.py`. Os textos ficam em `frame()`, dentro de `scene.py`.
