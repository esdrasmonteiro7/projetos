#!/usr/bin/env python3
"""Transcreve a narração com tempo de cada palavra (para sincronizar as cenas).

Uso:
  python3 tools/transcribe.py narracao.m4a saida.json [--model small]

Requer: pip install faster-whisper  (e ffmpeg no PATH).
Em ambientes que bloqueiam o host de "xet" do Hugging Face, rode com HF_HUB_DISABLE_XET=1.
Saída: lista de segmentos [{start, end, text, words: [{w, s, e}]}] e um resumo impresso "palavra@tempo".
"""
import json
import subprocess
import sys
import tempfile
import wave

import numpy as np
from faster_whisper import WhisperModel


def load_audio(path):
    with tempfile.NamedTemporaryFile(suffix='.wav') as tmp:
        subprocess.run(['ffmpeg', '-hide_banner', '-loglevel', 'error', '-y', '-i', path, '-vn', '-ac', '1', '-ar', '16000',
                        '-c:a', 'pcm_s16le', tmp.name], check=True)
        with wave.open(tmp.name) as wf:
            return np.frombuffer(wf.readframes(wf.getnframes()), dtype=np.int16).astype(np.float32) / 32768.0


def main():
    args = sys.argv[1:]
    model = 'small'
    if '--model' in args:
        i = args.index('--model'); model = args[i + 1]; del args[i:i + 2]
    src, out = args[0], args[1]
    m = WhisperModel(model, device='cpu', compute_type='int8')
    segs, _ = m.transcribe(load_audio(src), language='pt', word_timestamps=True, beam_size=5)
    res = []
    for s in segs:
        res.append({'start': s.start, 'end': s.end, 'text': s.text.strip(),
                    'words': [{'w': w.word.strip(), 's': round(w.start, 2), 'e': round(w.end, 2)} for w in s.words]})
        print(' '.join(f"{w.word.strip()}@{w.start:.2f}" for w in s.words), flush=True)
    json.dump(res, open(out, 'w'), ensure_ascii=False, indent=1)


if __name__ == '__main__':
    main()
