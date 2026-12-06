#!/bin/zsh
# Run a Blender script headless from the repo root.
#   ./blender/run.sh blender/scripts/test_cube.py [-- script args]
# Uses the Blender on the SSD; set BLENDER=/path/to/Blender to override.
set -e
ROOT="${0:A:h:h}"
BLENDER="${BLENDER:-/Volumes/Aditya ssd/Applications/Blender.app/Contents/MacOS/Blender}"
SCRIPT="$1"; shift
cd "$ROOT"
exec "$BLENDER" --background --factory-startup --python-exit-code 1 --python "$SCRIPT" "$@"
