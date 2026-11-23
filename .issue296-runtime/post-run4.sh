#!/bin/bash
cd ~/workspace/projects/he-piantor-case296b/.issue296-runtime
PY="~/workspace/tools/cad-venv/bin/python -u"
for v in lap winglap hingefill padcover; do
  echo "=== verify_$v ==="
  ~/workspace/tools/cad-venv/bin/python -u verify_$v.py > post-$v.log 2>&1
  echo "verify_$v exit=$? lines=$(wc -l < post-$v.log)"
done
~/workspace/tools/cad-venv/bin/python -u verify_surface.py --tag remodel > gate-remodel.log 2>&1
echo "verify_surface exit=$?"
echo POST4-DONE
