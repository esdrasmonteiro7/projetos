# Bom Gosto da Amazônia · Ano Novo 2027

- `../bom_gosto_ano_novo_flyer_stories.png`: flyer 1080x1920.
- `../bom_gosto_ano_novo_video.mp4`: vídeo 1080x1920, 30 fps, 14,4 s, com trilha original e efeitos sonoros.

Par das peças de Natal: usa as embalagens, a logo e as fontes de `../../bom-gosto-natal/projeto_fonte/`. O vídeo termina na arte do flyer, com o confete ainda caindo. Em `cena.js`: textos em `L`, tempos em `T`, posição das embalagens em `PK`. Se mudar os tempos, ajuste também `sfx.py` e `musica.py`.

A trilha foi composta em código para este vídeo (`musica.py`), sem uso de gravação ou melodia de terceiros. Os instrumentos são amostras da fonte MuseScore_General, de licença MIT (no Ubuntu: `apt install fluidsynth musescore-general-soundfont`).

```
node quadro.cjs flyer.png 2 flyer          # flyer
node render.cjs quadros                    # quadros do vídeo (menos de 1 min)
python3 sfx.py sfx.wav                     # efeitos sonoros (numpy, scipy, soundfile)
python3 musica.py musica.wav               # trilha (mais mido e fluidsynth)
python3 junta_audio.py musica.wav sfx.wav audio.wav   # mixagem final (mais pyloudnorm)
ffmpeg -framerate 30 -i quadros/f%04d.jpg -i audio.wav -vf "scale=in_range=pc:in_color_matrix=bt601:out_range=tv:out_color_matrix=bt709,format=yuv420p" -c:v libx264 -crf 17 -c:a aac -b:a 256k -t 14.4 video.mp4
```
