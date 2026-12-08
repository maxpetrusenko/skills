#!/bin/bash
# eval2: A and B with "Use the <name> skill." forced; C reused from eval (inert prompt difference). Marker ALL_DONE / FAILED.
cd "$(dirname "$0")"; E=$(pwd)
PATH=/opt/homebrew/bin:/usr/local/bin:$HOME/.local/bin:$PATH
trap 'echo "driver died line $LINENO" > "$E/FAILED"' ERR
set -eE
rm -f ALL_DONE FAILED
[ -d base ] || cp -R ../eval/base base
python3 plan.py
mkdir -p ../wt
xargs -P 2 -I{} python3 runner.py {} < order.txt
python3 aggregate.py > aggregate.out
n=$(ls results | wc -l)
[ "$n" -eq 18 ] || { echo "only $n results" > FAILED; exit 1; }
touch ALL_DONE
