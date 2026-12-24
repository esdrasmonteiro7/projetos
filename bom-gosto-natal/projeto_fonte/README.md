# Bom Gosto da Amazônia · Natal 2026

- `../bom_gosto_natal_flyer_stories.png`: flyer 1080x1920.
- `../bom_gosto_natal_video.mp4`: vídeo 1080x1920, 30 fps, 13 s, só efeitos sonoros (sem música).

O vídeo termina na arte do flyer: os dois saem da mesma cena, `cena.js`. Textos em `L`, tempos em `T`, posição das embalagens em `PK`.

```
node quadro.cjs flyer.png 2 flyer          # flyer
node render.cjs quadros                    # quadros do vídeo (cerca de 1 min)
python3 sfx.py sfx.wav                     # efeitos sonoros (numpy, scipy, soundfile)
ffmpeg -framerate 30 -i quadros/f%04d.jpg -i sfx.wav -vf "scale=in_range=pc:in_color_matrix=bt601:out_range=tv:out_color_matrix=bt709,format=yuv420p" -af volume=-6dB -c:v libx264 -crf 17 -c:a aac -t 13 video.mp4
```

As embalagens em `assets/` foram recortadas de quadros do vídeo "só os produtos" de 08/12/2026 (`recorte_embalagens.py`). Fonte: Montserrat (SIL OFL).
