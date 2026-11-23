#!/bin/bash
cd ~/workspace/projects/he-piantor-case296b/.issue296-runtime
PY=~/workspace/tools/cad-venv/bin/python
sed 's/freeze-solids.json/post-solids.json/' freeze_solids.py > post_solids.py
$PY post_solids.py > post-solids.log 2>&1
for v in corr hinge lap winglap hingefill padcover; do
  echo "=== verify_$v ==="
  $PY verify_$v.py > post-$v.log 2>&1
  echo "verify_$v exit=$? lines=$(wc -l < post-$v.log)"
done
$PY verify_surface.py --tag remodel > gate-remodel.log 2>&1
echo "verify_surface exit=$?"
echo POST-DONE
