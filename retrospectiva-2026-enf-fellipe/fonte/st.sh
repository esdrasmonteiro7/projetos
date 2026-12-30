#!/bin/bash
# st.sh name cols t... -> contact sheet (two browsers)
cd "$(dirname "$0")"; n=$1; c=$2; shift 2; d=st/$n; mkdir -p $d; rm -f $d/*.jpg; A=($@); h=$(( (${#A[@]}+1)/2 ))
timeout 55 node shot.mjs still $d ${A[@]:0:$h} & [ ${#A[@]} -gt 1 ] && timeout 55 node shot.mjs still $d ${A[@]:$h} & wait
python3 - $d $c ref/$n.jpg <<'P'
import sys,glob,cv2,numpy as np
F=sorted(glob.glob(sys.argv[1]+'/*.jpg')); c=int(sys.argv[2]); w=min(400,2000//c); R=[]
for f in F: i=cv2.resize(cv2.imread(f),(w,w*16//9),interpolation=cv2.INTER_AREA); cv2.putText(i,f.split('/')[-1][:-4],(6,20),0,.6,(0,0,255),2); R.append(i)
while len(R)%c: R.append(R[0]*0)
cv2.imwrite(sys.argv[3],np.vstack([np.hstack(R[k:k+c]) for k in range(0,len(R),c)]),[1,88])
P
