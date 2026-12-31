#!/bin/bash
# prev.sh name cols t... -> contact sheet ref/name.jpg
cd "$(dirname "$0")"; n=$1; c=$2; shift 2; rm -rf st/$n; timeout 45 node shot.mjs still st/$n "$@" || exit 1; python3 - $n $c <<'P'
import cv2,glob,sys,numpy as np
n,c=sys.argv[1],int(sys.argv[2]); W=min(500,2300//c); R=[]
for f in sorted(glob.glob(f'st/{n}/*.jpg')): i=cv2.imread(f); i=cv2.resize(i,(W,W*16//9),interpolation=cv2.INTER_AREA); cv2.putText(i,f[-11:-4],(4,16),0,.5,(0,0,255),1); R.append(i)
while len(R)%c: R.append(R[0]*0)
cv2.imwrite(f'ref/{n}.jpg',np.vstack([np.hstack(R[k:k+c]) for k in range(0,len(R),c)]),[1,91])
P
