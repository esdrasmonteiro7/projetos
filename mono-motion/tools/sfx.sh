#!/usr/bin/env bash
# Efeitos sonoros sintetizados (sem bibliotecas externas): whoosh, pop, brilho e "ding" de conclusão.
# Uso: tools/sfx.sh <pasta_saida>
set -euo pipefail
O=${1:-out/sfx}; mkdir -p "$O"
ff() { ffmpeg -hide_banner -loglevel error -y "$@"; }
# whoosh: ruído rosa filtrado, entra pela esquerda e sai pela direita
ff -f lavfi -i "anoisesrc=d=1.0:c=pink:a=0.6:r=44100" -filter_complex \
 "[0]highpass=f=250,lowpass=f=2600,asplit[l][r];[l]afade=t=in:d=0.35:curve=qsin,afade=t=out:st=0.35:d=0.5:curve=qsin[l2];[r]adelay=180,afade=t=in:d=0.5:curve=qsin,afade=t=out:st=0.55:d=0.45:curve=qsin,atrim=0:1[r2];[l2][r2]amerge=inputs=2,volume=0.55[a]" -map "[a]" "$O/whoosh.wav"
# pop grave + clique (detalhe laranja entrando)
ff -f lavfi -i "aevalsrc='0.55*sin(2*PI*68*t)*exp(-18*t)+0.18*sin(2*PI*1100*t)*exp(-60*t)|0.55*sin(2*PI*68*t)*exp(-18*t)+0.18*sin(2*PI*1100*t)*exp(-60*t)':s=44100:d=0.4" "$O/pop.wav"
# brilho (shimmer): parciais agudas com decaimento e eco curto
ff -f lavfi -i "aevalsrc='(0.10*sin(2*PI*1568*t)+0.08*sin(2*PI*2093*t)+0.06*sin(2*PI*2637*t)+0.05*sin(2*PI*3136*t))*(1-exp(-40*t))*exp(-2.6*t)*(0.75+0.25*sin(2*PI*9*t))|(0.10*sin(2*PI*1572*t)+0.08*sin(2*PI*2089*t)+0.06*sin(2*PI*2641*t)+0.05*sin(2*PI*3130*t))*(1-exp(-40*t))*exp(-2.6*t)*(0.75+0.25*sin(2*PI*9*t+1))':s=44100:d=1.6" -af "aecho=0.8:0.6:70|140:0.3|0.18" "$O/shimmer.wav"
# ding de conclusão (duas notas)
ff -f lavfi -i "aevalsrc='0.22*sin(2*PI*1318.5*t)*exp(-3.2*t)+0.06*sin(2*PI*2637*t)*exp(-5*t)+if(gt(t,0.09),0.2*sin(2*PI*1760*(t-0.09))*exp(-3*(t-0.09)),0)|0.22*sin(2*PI*1318.5*t)*exp(-3.2*t)+0.06*sin(2*PI*2637*t)*exp(-5*t)+if(gt(t,0.09),0.2*sin(2*PI*1760*(t-0.09))*exp(-3*(t-0.09)),0)':s=44100:d=1.4" -af "aecho=0.8:0.5:90:0.25" "$O/ding.wav"
echo "ok -> $O"
