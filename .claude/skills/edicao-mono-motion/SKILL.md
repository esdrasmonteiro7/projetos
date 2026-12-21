---
name: edicao-mono-motion
description: Edita vídeos verticais (Reels/TikTok/Shorts) no estilo padrão da casa, "Mono Motion" — monocromático, tipografia cinética letra a letra saindo do desfoque, objetos 3D cromados, UI de vidro, transições por zoom/íris — renderizados por código (HTML → MP4) com o motor em mono-motion/. Use sempre que pedirem para editar, animar ou montar um vídeo, reels, motion ou legenda animada.
---

# Edição no estilo Mono Motion

Este é o estilo de edição padrão a partir de 21/12/2026. Antes de criar qualquer cena, leia
`mono-motion/GUIA_DE_ESTILO.md` inteiro: paleta, tipografia, tempos de animação, catálogo de transições,
regras de som e o que é proibido. A referência viva é `mono-motion/projects/replica/` (refação quadro a quadro
do vídeo original); copie padrões de lá.

## Entrada

Pergunte (uma vez) o que a pessoa vai mandar, se não estiver claro:
- **Narração gravada** (preferido): áudio em `mono-motion/ref/` (fora do git).
- **Só o roteiro**: gere a voz com a API da ElevenLabs (host api.elevenlabs.io) se a credencial estiver válida;
  senão peça a narração gravada. Em 21/12/2026 a credencial salva era o *ID* da chave, não a chave `sk_…`.

## Fluxo

1. `cd mono-motion && npm install` (e `pip install faster-whisper` se for transcrever).
2. Transcreva: `HF_HUB_DISABLE_XET=1 python3 tools/transcribe.py ref/<audio> ref/<nome>.json`.
3. **Roteiro de beats**: um beat por ideia (0,8–1,5 s). Para cada beat escolha:
   texto (apoio peso 500 + impacto peso 800–900, máx. 3 linhas), a metáfora visual que mostra o *caminho* da ideia
   (não a palavra solta), fundo escuro/claro (troca = mudança de assunto) e a transição de saída
   (zoom através do objeto, íris, cortina diagonal, dissolve via cinza, morph). Mostre essa tabela à pessoa antes de animar.
4. Copie `projects/_modelo` para `projects/<nome>`; ajuste `duration`, `audio`, `lightTrack`.
   Escreva as cenas com `st.scene(inicio, fim, build)` usando `engine/components.js` (T + reveal, pushOut, blurIn,
   HighlightWord, Stroke + Glint, InputBar, Cursor, Waveform, Playhead, Picker, Glass) e `engine/objects3d.js`
   (View3D, Lens, Phone, RetroMac, Coin, Keycap, Speaker). Texto entra 0,1–0,3 s antes da palavra falada.
5. Confira: `node render/still.mjs projects/<nome> <tempos...> --out out/stills` e olhe as imagens.
   Verifique cada beat: contraste, nada estático > 0,5 s, uma ênfase por frase, sem cor.
6. Renderize: `node render/render.mjs projects/<nome> --out out/<nome>.mp4 --audio ref/<audio> --workers 4`.
7. Som: trilha discreta; efeito só em mudança importante; silêncio real quando o texto falar de pausa/silêncio.
8. Entregue o MP4 (1080x1920, 30 fps) e diga o que ficou de fora ou aproximado.

## Não fazer

Cor; fonte cursiva decorativa; legenda pulando palavra por palavra; efeito sonoro em toda vírgula;
ilustrar palavra solta; publicar a réplica (o conteúdo dela é do autor original).
