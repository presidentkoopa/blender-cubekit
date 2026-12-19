#!/bin/sh
# Show the exported HUD Machinegun in QuestZDoom 17.3 (headless rig) under BD22's old Machinegun.md3, side-on at eye
# height in MAP01, the new one cycling five poses; frames dumped every 40 tics.
# Needs the rig in /tmp/r (./qz), doom2.wad and the old model's folder (BD22 VR Reloaded src/models/bd/Machinegun).
# Usage: sh run_probe.sh <doom2.wad> <old model dir> <out dir>
HERE="$(cd "$(dirname "$0")" && pwd)"
W=$(mktemp -d); mkdir -p "$W/models/mghud" "$W/models/mgold" "$3"
cp "$HERE/MAPINFO.txt" "$HERE/MODELDEF.txt" "$HERE/zscript.txt" "$W/"
cp "$HERE/../export/machinegun_hud.md3" "$HERE/../export/machinegun_hud.png" "$W/models/mghud/"
cp "$2/Machinegun.md3" "$2/Machinegun.png" "$W/models/mgold/"
(cd "$W" && zip -qr "$W.pk3" .)
cd /tmp/r && QZ_DUMP_EVERY=40 QZ_DUMP_DIR="$3" QZ_RES=480 EGL_PLATFORM=surfaceless LIBGL_ALWAYS_SOFTWARE=1 \
  timeout 120 ./qz -iwad "$1" -file "$W.pk3" -nosound -warp 1 -skill 3 > "$3/out.txt" 2>&1
ls "$3"
