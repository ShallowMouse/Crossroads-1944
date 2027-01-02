#!/bin/sh
# bakeall.sh names : full-size skins, one after another
cd /home/claude/hq/arms44; for n in "$@"; do r=4096; grep -q "RES=2048" weapons/$n.py && r=2048; python3 skin.py $n $r 2 > work/$n.log 2>&1; echo "$n $(grep -c outwards work/$n.log)" >> work/done.txt; done
