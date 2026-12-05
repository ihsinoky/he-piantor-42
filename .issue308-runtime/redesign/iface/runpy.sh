#!/bin/bash
# Run a python script with the KiCad runtime's pcbnew available.
KR=~/workspace/projects/he-piantor-42/.issue129-runtime/kicad/usr
RED=~/workspace/projects/he-piantor-interfacedesign/.issue308-runtime/redesign
export PYTHONPATH="$KR/lib/python3/dist-packages:$RED:$RED/tooling"
export LD_LIBRARY_PATH="$KR/lib/x86_64-linux-gnu:$KR/lib"
exec python3 "$@"
