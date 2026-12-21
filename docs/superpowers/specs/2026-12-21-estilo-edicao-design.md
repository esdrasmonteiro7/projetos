# Estilo de edição "Mono Motion": design

## Intenção
Estudar o Reels de referência (96 s, @osantosslucas, sobre uma "skill de edição" para o Claude),
refazer o vídeo igual e transformar esse estilo no padrão de edição a partir de agora.
Os próximos vídeos serão montados pelo Claude, por código, nesse estilo.

## Metas
- Guia de estilo escrito (paleta, tipografia, ritmo, catálogo de animações, regras de som),
  derivado da análise quadro a quadro.
- Réplica 1080x1920 / 30 fps das ~55 cenas, sincronizada palavra a palavra com o áudio original,
  e um vídeo lado a lado (original | réplica) para conferência.
- Uma skill no repositório para que sessões futuras sigam o estilo automaticamente.

## Não-metas
- Objetos 3D idênticos pixel a pixel (ficam próximos, feitos em código).
- Publicar a réplica: ela é estudo privado; a voz e o conteúdo são do autor original.

## Anti-metas
- Cor, fonte cursiva gratuita, legenda palavra-por-palavra "pulando", efeito sonoro em toda vírgula
  (exatamente o que o próprio vídeo critica).

## Restrições
- Foto do criador substituída por avatar genérico.
- ElevenLabs está configurado com o ID da chave (não a chave `sk_`): geração de voz fica
  indisponível até corrigir; a transcrição é local (faster-whisper).

## Abordagens consideradas
1. **HTML/CSS/SVG + Three.js, renderizado quadro a quadro no Chromium (Playwright) → ffmpeg**: escolhida.
   Controle total e determinístico do tempo, desfoque/tipografia nativos do navegador, 3D real quando preciso.
2. Remotion: mesmo princípio, mas depende de download de binários extras e de um projeto React; mais pesado.
3. Editor manual (CapCut/After Effects) + guia: não serve, pois quem monta os vídeos é o Claude.

## Entrada dos próximos vídeos
Pergunta em aberto (narração gravada vs. roteiro). Escolha do builder: a skill aceita os dois:
áudio gravado → transcrição com timestamps → plano de cenas → render; roteiro → voz (ElevenLabs,
quando a chave for corrigida) → mesmo fluxo.

## Deixado ao builder
Estrutura de arquivos, biblioteca de componentes de cena, fontes (Inter/SF-like), pipeline de render.
