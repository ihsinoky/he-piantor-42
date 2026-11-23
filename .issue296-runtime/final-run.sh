#!/bin/bash
cd ~/workspace/projects/he-piantor-case296b/.issue296-runtime
PY=~/workspace/tools/cad-venv/bin/python
$PY -u post_solids.py > post-solids.log 2>&1
echo "solids done"
for v in corr hinge lap winglap hingefill padcover; do
  echo "=== verify_$v ==="
  $PY -u verify_$v.py > post-$v.log 2>&1
  echo "verify_$v exit=$? lines=$(wc -l < post-$v.log)"
done
$PY -u verify_surface.py --tag remodel > gate-remodel.log 2>&1
echo "verify_surface exit=$?"
echo FINAL-DONE
