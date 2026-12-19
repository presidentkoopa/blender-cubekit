#!/bin/sh
# Show the exported HUD Machinegun in QuestZDoom 17.3 (headless rig), cycling five poses, and dump frames.
# Needs the rig in /tmp/r (./qz) and doom2.wad. Usage: sh run_probe.sh <doom2.wad> <out dir>
HERE="$(cd "$(dirname "$0")" && pwd)"
W=$(mktemp -d); mkdir -p "$W/models/mghud" "$2"
cp "$HERE/MAPINFO.txt" "$HERE/MODELDEF.txt" "$HERE/zscript.txt" "$W/"
cp "$HERE/../export/machinegun_hud.md3" "$HERE/../export/machinegun_hud.png" "$W/models/mghud/"
(cd "$W" && zip -qr "$W.pk3" .)
cd /tmp/r && QZ_DUMP_EVERY=40 QZ_DUMP_DIR="$2" QZ_RES=480 EGL_PLATFORM=surfaceless LIBGL_ALWAYS_SOFTWARE=1 \
  timeout 120 ./qz -iwad "$1" -file "$W.pk3" -nosound -warp 1 -skill 3 > "$2/out.txt" 2>&1
ls "$2"
