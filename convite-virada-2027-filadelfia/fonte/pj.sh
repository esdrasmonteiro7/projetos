#!/bin/bash
# rest of the matte -> cutout -> 60 fps in-betweens
cd /tmp/claude-0/s/022344465490/scratchpad/v4
for k in 0 1; do python3 md.py $k 2 & done; wait
for k in 0 1 2; do python3 cut.py $k 3 & done; wait
for k in 0 1 2; do python3 c60.py $k 3 & done; wait; echo PASTOR_PRONTO
