#!/bin/bash
# eval3: humanizer A/B with forced load and the Skill tool allowed; C reused. Smoke-load first. Marker ALL_DONE / FAILED.
cd "$(dirname "$0")"; E=$(pwd)
PATH=/opt/homebrew/bin:/usr/local/bin:$HOME/.local/bin:$PATH
trap 'echo "driver died line $LINENO" > "$E/FAILED"' ERR
set -eE
rm -f ALL_DONE FAILED
[ -d base ] || cp -R ../eval/base base
git -C ../repo fetch -q origin
git -C ../repo checkout -q -B audit origin/chore/agent-text-audit
python3 ../repo/scripts/smoke-load.py --invoke humanizer > smoke.txt 2>&1 || true
python3 plan.py
mkdir -p ../wt
xargs -P 2 -I{} python3 runner.py {} < order.txt
python3 aggregate.py > aggregate.out
n=$(ls results | wc -l)
[ "$n" -eq 6 ] || { echo "only $n results" > FAILED; exit 1; }
touch ALL_DONE
