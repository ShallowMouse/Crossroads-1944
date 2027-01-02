#!/bin/sh
# waits for whatever is baking, then does these
while pgrep -f "bakeal[l].sh" >/dev/null; do sleep 5; done; exec sh /home/claude/hq/arms44/bakeall.sh "$@"
