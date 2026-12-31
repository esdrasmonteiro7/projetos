#!/bin/bash
# four browsers share the 3600 frames; a second pass fills anything missing
cd "$(dirname "$0")"; rm -f out/*.k out/*.t; for p in 1 2; do for i in 1 2 3 4; do node shot.mjs range out 60 0 60 4 $i & done; wait; rm -f out/*.k out/*.t; done; echo "quadros $(ls out | wc -l)"
