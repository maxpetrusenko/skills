#!/bin/bash
# Driver: build, plan, 27 runs (2 concurrent), probes+judge+leak audit per run, aggregate. Marker: ALL_DONE or FAILED.
cd "$(dirname "$0")"; E=$(pwd)
PATH=/opt/homebrew/bin:/usr/local/bin:$HOME/.local/bin:$PATH
trap 'echo "driver died line $LINENO" > "$E/FAILED"' ERR
set -eE
rm -f ALL_DONE FAILED
git -C ../repo fetch -q --tags
bash build.sh
python3 plan.py
mkdir -p ../wt
xargs -P 2 -I{} python3 runner.py {} < order.txt
python3 aggregate.py > aggregate.out
n=$(ls results | wc -l)
[ "$n" -eq 27 ] || { echo "only $n results" > FAILED; exit 1; }
touch ALL_DONE
