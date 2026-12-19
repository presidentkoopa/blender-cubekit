# HUD models: first-person guns with moving parts, built and shipped with no Blender

Asked for by presidentkoopa on 2026-12-19: *"eventually i'd like it to make full hud models for me"*, and for the
first one, BD22's Machinegun, *"fully articulated and separable ... an interesting experiment in building a possible
new, more natural reload system."* This page is what CubeKit now does for that, and how to use it. The worked example
is [`examples/hud_machinegun/`](../examples/hud_machinegun/README.md).

## The route

```
design.py (forge.Model, named parts)          the shape, as for any Forge gun
   -> forge_rig.Rig                           every part: a pivot, an axis, a range, a parent
   -> poses (a dict per reload step)          the reload, one pose per step
   -> forge_render  -> PNG sheets             look at it: views, poses, beside the old model
   -> forge_vrcheck -> VRCHECK.md             can a hand grab it, how far does it travel
   -> forge_md3     -> MD3 + palette PNG      one surface per part, one frame per pose
                    -> parts/*.md3            one file per surface (same frames)
                    -> MODELDEF.layers.txt    layers from the one MD3 (SurfaceSkin)
                    -> ramps/*_ramp.md3       one file per HAND-DRIVEN part, a frame per step of its range
   -> forge_rig.collisions -> COLLISIONS.md   parts through parts, every pose
   -> forge_rig.tween -> film (GIF + MD3)     the whole reload with in-betweens
   -> forge_kvx     -> pickup .kvx            the same design as a world voxel
   -> engine probe (optional)                 the MD3 on an actor in QuestZDoom 17.3, frames dumped
```

All of it is plain Python 3 + numpy + Pillow. Blender is not needed at any step (it still opens the same design
through `forge_bl.py` when you want to hand-edit).

## The new files

| File | What it does |
| --- | --- |
| `forge_mesh.py` | `merged_faces(model)`: same-colour neighbouring sides become one quad, at whole and quarter cube level. With flat colours (`forge.NOISE = 0`) a 100-unit gun goes from ~80 000 quads to ~7 000. |
| `forge_rig.py` | `Rig.from_model(model)`: one rigid piece per forge part. `hinge(part, pivot, axis, limits, parent)`, `slide(part, axis, limits, parent)`, `free(part)` (placed by a 4x4 per pose: a box that comes off, a belt link), `fixed(part, parent)`. `add_faces(part, faces, rest)` adds a part made from another small model (a round, a link, a 40 mm grenade) so many copies can follow a path. `pose_tris(pose)` for the renderer; `table()` writes the parts / pivots / ranges table. Out-of-range values raise. A pose may hide parts: `'_hide': [...]`. |
| `forge_render.py` | A software renderer: orthographic, z-buffered, the model's own per-side shading (no lights, as in the game), a dark outline where depth jumps. `render(tris, yaw, pitch, size, bounds)`, `frame_bounds(sets, ...)` (several poses framed alike), `sheet(items)`, `md3_tris(md3, frame, texture)` (draws any MD3, e.g. the old model, for "beside" sheets). |
| `md3io.py` | Reads and writes MD3 (surfaces, frames, packed normals). |
| `forge_md3.py` | `export(rig, poses, dir, name, xform)`: the MD3s and the palette skin. `export_ramp(rig, part, values, ...)`: one MD3 for one hand-driven part, a frame per value. `xform` moves the model into the game's frame (for the Machinegun: the old file's 34.6 degree tilt and its mirrored y, so the old MODELDEF offsets and hand fit apply unchanged). |
| `forge_vrcheck.py` | `report(rig, grabs, grip, travels, poses)`: each grab target's size, its middle side (should be 2 or more units, about 2 cm), its distance from the main grip and its travel. |
| `forge_chain.py` | Strings of identical pieces along a path: `chain_mats(path, pitch, count, across)` gives a 4x4 per piece (a belt's rounds, a chain's links), `plane_path`, `sag` (a hanging curve), `chain_pose` (the rig value for a piece on a new path). |
| `forge_rig.tween(rig, a, b, t)` | In-betweens: hinges and slides by their value, free parts turned part way (slerp) about their own pivot, so a swinging part swings. `blend_mats` underneath. |
| `forge_rig.collisions(rig, pose, solids, ignore)` | Parts that pass through other parts in a pose (face samples pushed inward, tested against the other part's cells); `where=True` gives the spots. Found 13 real faults on the Machinegun in one run. `Occupancy(model, part, rest)` + `collisions_fast` do the same about 60 times faster (0.2 s a pose). |
| `rig.grab(name, part, point, yaw, pitch, roll)`, `grab_mat`, `grab_point` | Where a hand takes hold, in the held part's rest frame, so it rides the part in every pose. `forge_vrcheck.sight_check(rig, pose, grab, view)` says whether the player can see it (`forge_render.render(return_ids=True)`). |
| `forge_chain.even`, `blend_paths` | A belt between two lies blended by its path, so every in-between is still a belt. |
| `forge_md3.modeldef(...)`, `export(groups=)` | MODELDEF layers from one MD3 by SurfaceSkin; parts grouped into shared surfaces to stay under the engine's 32. |
| `forge_md3.zscript_geo(rig, cls, xform, ramps)` | ZScript constants for the game's hand reload from the rig: hinge pivots and axes, slide directions, ranges, ramp frame counts, grab points, in the exported MD3's frame (a mirroring export flips hinge axes so the angles still mean the same). Tested: the numbers turn the exported rest frame into the exported pose. |
| `forge_rig.exploded(rig, pose, spread, lift)` | An exploded view (parts placed directly via the pose's `'_world'`): shows every part is its own piece. |
| `forge_kvx.py` | A forge.Model to a KVX voxel with no Blender, any voxel size (`unit=0.25`: a quarter cube per voxel; `unit=1.0`: a whole cube, colour by majority), exact slab face bits, pivot `bottom` / `centre`, `depth=N` to press it flat like the BD voxel pack's weapon pickups. The same design gives the HUD model and the world pickup. |
| `tests/run_hud.py` | Checks all of the above on a small hinged box, no Blender. |

## How to build one

1. **Units.** One main cube = one game unit. The old HUD model is the size reference: read it with `md3io`, find its
   tilt (the Machinegun's lies 34.6 degrees nose down) and draw it beside yours at the same scale from the start
   (`make.py`'s `_beside.png`). Half and quarter cubes for the detail a VR player sees up close.
2. **Flat colours, measured.** `forge.NOISE = 0` at the top of the design: the series' voxels are flat colours, and
   only flat colours merge into few faces. Take the colours from the old model's own texture, weighted by area (the
   Machinegun's: body 24-32, grip 64, camo (80-88, 72, 56) / (72, 96, 64) / (128, 128, 96)), a dozen named colours
   at the top of the file, darks lifted about 10 so shapes read in a headset.
3. **One part per thing a hand or a reload moves** (`m.part = 'feed_cover'`), and separately for what rides on it
   (`rear_sight` with parent `feed_cover`). Parts that sit inside others (a bolt, the rounds in a tray) are parts too:
   they show when a cover opens.
4. **Small repeated things** (rounds, links, grenades) are their own little `forge.Model`, added with
   `rig.add_faces(name, faces, rest)` once per copy. They never share grid cells with the gun, so any number of them
   can lie along a curve.
5. **Joints.** Pivot on the real hinge line; the range in the joint, so a pose out of range fails loudly. Angles are
   right-hand rule about the axis: with axis (0, 1, 0) a positive angle lifts whatever is BEHIND the pivot (-x).
6. **Poses.** A list of `(name, {part: value or 4x4, '_hide': [...]})`. Name them by the reload step. Free parts
   (a box) get a function of one number (0 seated ... 1 away) so the same move gives poses and ramps. Give free parts
   a pivot at their centre (`rig.free(part, pivot=...)`) so in-betweens turn them about it.
7. **Check every pose for parts through parts** (`forge_rig.collisions`, `make.py --check`). Numbers in a design are
   not the cells you get: a box from -2.75 with half-cube edges reaches -3.0, and a part placed at -2.75 next to it
   collides the moment it moves. Only the check shows that.
8. **Look, every pass.** Six views, the pose sheet (camera chosen so every moving part shows: for a belt on the
   left, behind-left and above), the beside sheet, a large hero picture. Write down the worst thing; fix it next.
9. **Export** in the old model's frame (`xform`), read it back and draw it (`_export_check.png`), and if you can, put
   it on an actor in the engine.

## What the game does with it (QuestZDoom 17.3 / GZDoom MODELDEF)

- **One file, frames = poses.** `machinegun_hud.md3`, frame N = pose N. A MODELDEF `FrameIndex <sprite> <frame> 0 N`
  per state shows a pose. A part hidden in a pose is folded to one point in that frame (draws nothing), so one file can
  show a box present or gone.
- **The engine blends frames in straight lines.** A hinged cover blended from 0 to 80 degrees gets shorter half way.
  Hand-driven parts therefore come as **ramps**: a frame every 10 degrees (cover) or 2 units (handle), and the script
  picks the frame from the hand's position. Use `NoInterpolation` where a part jumps.
- **Layers from ONE file (proven in the engine).** `forge_md3.modeldef(rig, cls, path, name, place, layers)` writes
  a MODELDEF block per layer: the same MD3, with `SurfaceSkin` giving every surface that is not this layer's a clear
  skin (BD22 VR Reloaded's `MODELDEF.rsr` already does this to split `Machinegun_rsr.md3` into gun and box). Each layer
  shows its own frame, so the cover can be up while the belt is half lifted and the launcher open. In QuestZDoom 17.3
  five actors on one spot built one gun that way (`examples/hud_machinegun/engine_probe/layers/`).
- **At most 32 surfaces.** `SurfaceSkin` refuses surface 32 and up ("Invalid MD3 Surface 32"). A surface is only a
  group of vertices: parts that share a layer can share a surface and still move separately in every frame
  (`export(..., groups={'belt': [...]})`). The Machinegun: 41 parts, 24 surfaces.
- **A part per layer.** The existing VR reload already draws moving parts on their own PSprite layers (the rifle
  launcher's tube, `rsr_m203.zs`, layers 2130-2131). A ramp MD3 per part fits that: the layer's sprite frame picks the
  ramp frame. All part files share one space, so every layer uses the gun's own Scale / Offset / angles.
- **Winding and normals.** Front faces are clockwise seen from outside (as `kvx2md3.py`, proven in QuestZDoom);
  `forge_md3` works it out per face after `xform`, so a mirrored export is still right. Normals are flat and outward.
  (A bug found by `tests/run_hud.py`: a straight-down normal must pack as latitude 128 in the HIGH byte.)
- **Size.** The Machinegun: 7 900 quads, 24 surfaces (41 parts), 18 frames, about 4.8 MB; the old model is 5.1 MB.

## Known limits

- 32 surfaces at most for `SurfaceSkin` (above); `forge_md3.export` warns, `modeldef` refuses.
- MD3's own limit is 4 096 vertices per surface in Quake 3; GZDoom does not hold to it, but a tool that does would
  need big parts split (`kvx2md3.py` has `--split`).
- Old GZDoom builds allowed 4 models per frame (`MAX_MODELS_PER_FRAME`); 37 part files in separate model slots of one
  frame would need a newer engine. One file with surfaces, or layers, avoids that.
- No hands yet: the poses are the gun alone. The hand-fitting tools (`vr-hand-fitting`, BD22 VR's `tools/handfit`)
  can fit hands to any pose, since every pose is a frame in the same space as the old model. A first try at drawing
  the fitted hand (`fbx_hv_Machinegun_R.md3`) through BD22 VR's HUD chain (`gunplace.to_local_ao`) put it over the
  receiver's rear on the old gun too: the hand's layer placement needs one more step that was not found in time.
