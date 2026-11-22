#!/bin/bash
cd ~/workspace/projects/he-piantor-case296b/.issue296-runtime
PY=~/workspace/tools/cad-venv/bin/python
$PY freeze_solids.py > freeze-solids.log 2>&1
for v in corr hinge lap winglap hingefill padcover; do
  echo "=== verify_$v ==="
  $PY verify_$v.py > freeze-$v.log 2>&1
  echo "verify_$v exit=$? lines=$(wc -l < freeze-$v.log)"
done
echo FREEZE-DONE
