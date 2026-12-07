#!/bin/bash
# Sync this project into the two deploy clones (run from project root after `npm run build`).
# Touches ONLY: lucky-lights-slots (whole repo = source + docs/) and orlandochaidez.github.io/arcade/lucky-lights-slots/.
set -euo pipefail
P=$(pwd); D=${DEPLOY_DIR:-/workspace/work/df-deploy}
cd "$D/lucky-lights-slots"
git rm -rqf --ignore-unmatch . >/dev/null
git -C "$P" archive HEAD | tar -x -C .
rm -rf docs && mkdir docs && cp -r "$P/dist/." docs/ && touch docs/.nojekyll
git add -A
cd "$D/orlandochaidez.github.io"
rm -rf arcade/lucky-lights-slots && mkdir -p arcade/lucky-lights-slots && cp -r "$P/dist/." arcade/lucky-lights-slots/
git add -A arcade/lucky-lights-slots
OTHER=$(git status --porcelain | grep -v " arcade/lucky-lights-slots/" || true)
if [ -n "$OTHER" ]; then echo "Refusing: changes outside arcade/lucky-lights-slots:"; echo "$OTHER"; exit 1; fi
echo synced
