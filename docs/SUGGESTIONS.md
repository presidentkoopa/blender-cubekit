# Suggestions for CubeKit: what would make it better, especially for full HUD models

Asked for by presidentkoopa on 2026-12-19: *"suggest absolutely anything for cubekit to make it a better tool,
eventually i'd like it to make full hud models for me."* Written while building the HUD Machinegun
(`examples/hud_machinegun/`) and the BD22 pickups the same day (`rsq_brutaldoom_reloaded/tools/voxpickups/CUBEKIT_NOTES.md`).
Each item says what and why. **Built** = done on the `hud-machinegun` branch.

## Top ten (most value for full HUD models)

1. **Hands in the poses.** A HUD model is gun + hands. The rig should take a hand (the series' fitted hand MD3s, or a
   CubeKit hand) as parts with their own joints, parented to the grip or to the part they hold, so a pose is "cover
   up, the off hand on the latch". Why: the reload proposal is all about where the hand is; today it can only be
   described. (Half built: `examples/hud_machinegun/hands.py` places blocky gloves per pose by a grab point in the
   held part's rest frame (now `rig.grab`), so the hand rides the part; next: real finger joints and the series'
   fitted hands.)
2. **Pose blending and in-betweens made by the kit.** Today each pose is written by hand. A `rig.tween(pose_a,
   pose_b, n)` (hinges by angle, free parts by rotation + move, belt by path) would give the in-between frames the
   engine needs (it blends vertices in straight lines, so a turning cover shrinks half way). Why: smooth animations
   with no extra work, and no shrinking covers. (**Built**: `forge_rig.tween`, belts blended by their path
   (`forge_chain.blend_paths`), `make.py --film`. Still to do: timing per step, and ease in / out.)
3. **A belt / chain tool in the framework** (now inside the example). `chain(template, path, pitch)` with paths made
   of control points, links that keep their spacing, and an optional sag. Why: belts, chains, cables, slings, hoses:
   every machine gun, chainsaw and flamethrower has one. (**Built**: `forge_chain.py`; next: smooth curves through
   the control points instead of straight runs, and pieces that bend at their joints.)
4. **A Blender-free KVX exporter** (`forge_kvx.py`: quarter cube = one voxel, palette to 254, pivot). Why: the same
   design could ship as a pickup voxel and a HUD model; the pickup work had to write its own. (**Built**: any voxel
   size, exact face bits, `depth=` to press a pickup flat like the pack's; the Machinegun's pickup voxel comes from the
   same design.)
5. **The whole reload as a script for the game.** Write the ZScript constants (part pivots, travel, ramp frame
   counts, grab points, snap distances) from the rig, so the VR reload code and the model never disagree. Why: today
   the numbers in `rsr_m203_geo.zs` are measured by hand from models. (**Built**: `forge_md3.zscript_geo`, in the
   MD3's frame; next: also in the controller's frame through the MODELDEF placement, as BD22 VR's port tools do.)
6. **Grab points as data.** `rig.grab('feed_cover', at=(25, 0, 5), radius=3, kind='pinch')`: drawn on check
   renders as markers, written to the game script (5), and checked (size, reach from the grip, not hidden behind
   another part in the player's view). Why: "can a hand find it" is the whole question for VR. (**Built**:
   `rig.grab` / `grab_mat`, `forge_vrcheck.report` (size, reach, travel) and `sight_check` (seen from the player's
   place or not); next: markers on the renders and a snap radius per grab.)
7. **Beside-the-reference renders as a standard step.** Load the old model (MD3, KVX, sprite), draw it next to the
   new one at the same scale and angles, every build. Why: it caught the stock, box size and launcher colour here in
   one look, and it was the pickup work's main lesson too. (**Built** in the example's make.py; should become
   `forge_compare.beside(model, ref)`.)
8. **A pose-aware collision check.** For each pose, report parts that pass through each other (cell overlap after
   the transforms, at quarter-cube resolution). Why: belts going through box walls and covers through sights were
   only found by looking. (**Built**: `forge_rig.collisions`, and `collisions_fast` on boolean grids, 0.2 s a pose;
   it found 13 faults at once, then 5 more over later passes. Next: sweep the in-betweens too.)
9. **Engine round trip as one command.** (Half built: `examples/hud_machinegun/engine_probe/run_probe.sh` shows the
   export beside the old model in QuestZDoom 17.3.) `forge_game.py show design.py --poses` builds a probe pk3 (as
   `engine_probe/`), runs the headless QuestZDoom rig, and returns a contact sheet. Why: the engine showed what
   pictures cannot (frame blending, real lighting, scale in the world).
10. **Raised and stamped lines that do not stack** (`raised(..., once=True)` / `raise_cells(cells, side, col)`), and
    **protected colours** in any colour cut. Why: both cost the pickups a round; both apply to rails, lettering and
    accent stripes on HUD guns.

## Building shapes

- **Shapes along a path**: tubes, rails and cables that follow a polyline (gas tubes, sling, handles), with the
  cube size stepping down at bends.
- **Repeat / array**: `m.repeat(fn, n, step)` for rail teeth, vents, rings, ribs. Every gun has a dozen loops for these.
- **Picatinny rail, vent row, knurl, checkering, rivet row** as named pieces in `forge_parts.py` (checker exists).
- **Mirror and symmetry helpers per part** (a part built on one side, mirrored, kept one part).
- **Bevel that respects parts**: bevelling only where a part shows, not where it meets another part.
- **Text / stencils** in quarter cubes from a tiny pixel font (box markings like "5.56 MM / 100 RDS").
- **Bigger cube sizes (6.8, 13.6 mm)** from the roadmap: big flat bodies in fewer, larger cubes look more like the
  series' voxels.

## Colour and look

- **Palettes as files** (`palette_bd22.py`): the series' colours named once, picked by every design; a check that a
  design uses only those.
- **Pixel camo / pattern paints** as paints in `forge_parts.py` (the example's `_camo`): woodland, desert, digital,
  hazard stripes.
- **A "readability" render**: the model at the size it is seen in the headset, in dim light, as a silhouette, so dark
  parts that vanish are found. Near-black at 40 read as a blob; 47-50 worked.
- **Wear that knows the hand**: brighter worn steel where a hand or a moving part rubs (latch, handle, tray), from the
  grab points. Real guns wear there; it also shows the player where to grab.
- **Emissive parts** (a sight dot, a counter) written to a brightmap.

## Articulation and reloads

- **Joint kinds**: hinge, slide, free, fixed are built; add **screw** (turn + move: suppressors, caps), **ball**
  (slings), **spring return** (a value it goes back to when let go) and **detents** (positions it clicks into).
- **Limits that depend on other parts** ("the box only comes off with the cover up").
- **Ramps for free parts** from a path function (done for the box), and for whole sub-assemblies (belt + box).
- **Recoil and fire poses** by rule: bolt back, trigger back, muzzle up a few degrees, the belt moved one link.
- **Spent links and cases** as parts that spawn at the chute and the port (positions written for the game's debris
  actors).
- **Reload timelines**: a list of (time, pose) that renders as a strip and exports as MD3 frames with the timing as
  MODELDEF / state durations.

## Export and the game

- **Ramps for every moving part by default**, and a MODELDEF writer for them (the sketch here was written by hand).
- **Split surfaces over 4 096 vertices** for strict MD3 tools.
- **Texture atlas with padding** for parts that will be mip-mapped far away (the palette skin works because every
  colour is a 4 x 4 square sampled in its middle).
- **IQM export** (real bones, one file, no per-frame vertex copies) for engines that read it: smaller files and
  smooth rotations. Worth a test in QuestZDoom 17.3.
- **Write the old model's frame automatically**: read its MD3, find its tilt (principal axis), its bore height and
  its handedness, and give the `xform` (done by hand here: 34.6 degrees, mirrored y, bore +1.5).

## Workflow

- **A design checklist run by make**: parts named, every hand-touched part has a joint, every joint used by a pose,
  every pose in range, every grab target passes, nothing hidden that should not be.
- **Iteration log helper**: `forge_log.py add "what changed" "what it showed" "next"` with the time, and milestone
  renders copied by tag.
- **Diff renders**: two iterations side by side, changed pixels marked.
- **Faster renders**: numpy per-triangle loops do 150 000 triangles in 2 s; a vectorised rasteriser or the merged
  quads drawn as rectangles would make a 20-picture sheet take a couple of seconds.
- **Docs for the HUD route in the add-on**: a button that loads a design's poses into Blender's timeline, so a
  pose can be tweaked by hand and written back to the design file as numbers.

## Found on this branch, for the next one

- **32 surfaces for SurfaceSkin.** QuestZDoom 17.3 refuses `SurfaceSkin` on surface 32 and up. Parts that share a
  layer should share a surface by default (built: `export(groups=)`; next: choose the groups from the layers).

- **Hands through the series' HUD chain.** Drawing `fbx_hv_Machinegun_R.md3` with MODELDEF.rsq's numbers through
  `gunplace.to_local_ao` did not land it on the grip, even on the old gun: the hand's own layer placement (hook) has
  a step more. Worth solving once, in CubeKit, so every HUD model can be checked with its real hand.
- **Edge snapping moves surfaces.** A box from -2.75 with half-cube edges fills to -3.0. A `Model.extent(part)` that
  reports a part's real cell bounds would stop parts being placed from the design numbers alone.
- **MD3 frame blending is linear.** Any rotation over ~20 degrees needs in-between frames or NoInterpolation.

## Found and fixed on this branch

- `md3io.pack_normal`: a straight-down normal must be latitude 128 in the HIGH byte (it was written as longitude
  128): every downward face would have been lit wrong. Found by `tests/run_hud.py`.
- `Model.faces()` gives one quad per whole cube side; with flat colours that is ~10x more than needed:
  `forge_mesh.merged_faces`.
