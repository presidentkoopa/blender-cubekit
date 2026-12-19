# Example: BD22's Machinegun as an articulated HUD model

A worked example of CubeKit's HUD-model route ([docs/HUD_MODELS.md](../../docs/HUD_MODELS.md)): BD22's Machinegun
(the M249-style machine gun with the under-barrel 40 mm launcher and the 100-round box), rebuilt as a CubeKit design
where every part a reload or a hand touches is its own piece with its own pivot, treated as **belt-fed** from its box.
Built for presidentkoopa's BD22 VR Reloaded as an experiment in a more natural VR reload. Game models normally live
outside this repo; this one stays here as the example.

![hero](renders/i43_hero.png)

The reload, tweened (forge_rig.tween, the belt blended by its path): ![reload](renders/i43_reload.gif)

Where the hands go: ![hands](renders/i43_hands.png)

Every part its own piece: ![exploded](renders/i43_exploded.png)

## Run it

```
python3 examples/hud_machinegun/make.py i43 [--nocheck] [--film]   # ~50 s with the checks (+40 s film), no Blender
```
Writes `renders/<tag>_*.png`, `export/` (MD3s and skin), `RIG.md` (parts, pivots, ranges) and `VRCHECK.md`.
`engine_probe/run_probe.sh` shows the export on an actor in QuestZDoom 17.3 (headless rig).

## Files

| File | What |
| --- | --- |
| `machinegun.py` | The design: colours and sizes as named settings, `build()` (the gun), `round_model()`, `tab_model()`, `grenade_model()`, the belt path, `machinegun_rig()` (joints), `poses()` (the reload). |
| `make.py` | Builds, renders, exports, checks. |
| `exploded.py` | The exploded view: `python3 exploded.py <tag>`. |
| `hands.py` | Blocky gloves placed per pose at the part they work (pictures only): `python3 hands.py <tag>`. |
| `RIG.md` | Every part: how it moves, pivot, axis, range, parent (written by make.py). |
| `VRCHECK.md` | Every grab target: size, distance from the grip, travel (written by make.py). |
| `export/machinegun_hud.md3` + `.png` | One MD3, 24 surfaces (41 parts: one surface per part, the belt and the spent case + link grouped), 18 frames (one per pose), in the old Machinegun.md3's frame. |
| `export/parts/*.md3` | The same, one file per surface. |
| `export/MODELDEF.layers.txt` + `rsr_clear.png` | Five layers from the one MD3 (forge_md3.modeldef), tested in QuestZDoom 17.3. |
| `export/ramps/*_ramp.md3` | Hand-driven parts, a frame per step of their range. |
| `MODELDEF.hud_machinegun.txt` | A sketch of how it would be attached in BD22 VR Reloaded (not wired in). |
| `ITERATIONS.md` | The log of every pass. |
| `COLLISIONS.md` | Parts through parts, per pose (make.py --check). |
| `export/rsq_mghud_geo.zs` | ZScript constants for the hand reload, written from the rig (pivots, axes, ranges, ramp frames, grab points); compiles in QuestZDoom 17.3. |
| `export/machinegun_pickup.kvx`, `machinegun_pickup_flat.kvx` | The world pickup as a voxel from the same design (forge_kvx), and pressed to 5 voxels thick like the pack's. |
| `export/ramps/machinegun_hud_belt_ramp.md3` | The belt (tab + 16 pieces) as one file, 9 frames from a fresh box to the tray. |
| `renders/` | Milestone renders; `reference/` the old model, measured. |
| `engine_probe/` | The probe pk3 source and the script that shows the export in QuestZDoom. |

## Milestone renders

| Render | Shows |
| --- | --- |
| `renders/i01_*`, `i02_*` | The first build, then after merging faces. |
| `renders/i09_poses.png`, `i16_poses.png` | The belt reload pose by pose: first readable, then collision-free with the folded belt. |
| `renders/i12_engine_qzdoom17.3.png` | The first export in QuestZDoom 17.3. |
| `renders/i15_*` | The look after matching the old model's stock and rail. |
| `renders/i18_close.png`, `i18_hero.png` | Up close from behind the grip. |
| `renders/i21_beside.png`, `i27_beside.png` | Beside the old Machinegun.md3, same scale. |
| `renders/i22_*`, `i27_engine_beside_qzdoom17.3.png` | Old (top) and new (bottom) together in QuestZDoom 17.3. |
| `renders/i23_pickup_kvx.png` | The same design as a pickup voxel. |
| `renders/i25_fire.png` | A shot: the belt one link along, link and case out. |
| `renders/i26_front.png` | The front end beside the old one. |
| `renders/i27_beside.png`, `i27_engine_beside_qzdoom17.3.png`, `i28_engine_layers_qzdoom17.3.png` | Mid-way: beside the old model; old and new in the engine; five layers of one MD3 at five frames in the engine. |
| `renders/i30_poses.png` | All 17 poses of iteration 30, collision-free. |
| `renders/i31_pickup_beside_pack.png` | Our pickup voxel beside the BD pack's Machinegun pickup. |
| `renders/i43_hands.png` | Where the hands go, step by step. |
| `renders/i43_exploded.png` | Exploded: every part its own piece. |
| `renders/i36_belt.png` | The belt with link tongues: one belt, not loose rounds. |
| `renders/i39_pickup_flat.png` | Pickup voxels: the pack's, ours, ours pressed flat like the pack's. |
| **`renders/i43_*`** | **Final**: views, poses (18), launcher, hero, beside the old model, export check, the reload GIF (belt blended by its path), hands, exploded, and in QuestZDoom 17.3: beside the old model, and five layers at five frames. |

## The parts (see RIG.md for numbers)

Receiver (root) with the feed tray inside; **feed cover** hinged at its front (0-80 degrees, opens rear end up), with
the rail, the feed pawl arm underneath and the rear sight riding on it; stock; pistol grip; trigger (hinge, 14
degrees); trigger guard; **charging handle** on the right (slides 12 back) and the **bolt** behind the ejection port
(slides with it); handguard; **barrel** group (slides forward 30 for a barrel change) with the heat shield, gas block,
front sight and the **carry handle** (folds down 95 degrees); the **ammo box** (free: unhooks at its front latch,
tilts 18 degrees, drops away); the **belt**: a starter tab and 16 round-and-link pieces that follow a path for each
pose (in the tray, lifted, hanging out of a fresh box); the **launcher**: mount and breech block, guard, its own
trigger, the **tube** (slides 11 forward to open, as the M203), a hinged **leaf sight** and a **40 mm round**; and for the
fire pose a **spent case** and an **empty link**. 41 parts, 18 poses.

## A more natural reload, as a proposal

Each step names what the off hand grabs, which way it moves, what the gun does and what the player hears. The current
VR reload (`zscript/rsr/`) already does the box as one step (`RSR_Box` in Machinegun.dec) and the launcher tube by hand
(`rsr_m203.zs`); this splits the box into the steps a real belt-fed gun has.

| Step | The off hand | The gun | Sound / feel |
| --- | --- | --- | --- |
| 1. Cover up | Thumb under the **cover latch** (the bright tab at the cover's rear, 19 units from the grip), lift up and forward. | The cover turns about its front hinge, 0 to 80 degrees, following the hand (ramp frame = angle / 10). Past 70: it stays up. Firing is off while it is up. | Latch click at 5 degrees; a stop clunk at 80. |
| 1b. Old belt out | Lift the end of the old belt out of the tray by its last round and let it hang. | The belt's pieces follow the hand (the old_belt_out pose). | Links rattle. |
| 2. Box off | Grab the **box** (9 x 8 x 11), pull down. | The box unhooks (tilts 18 degrees about its top-left edge), then follows the hand. The belt end left in the tray goes with it. Let go anywhere: it drops (the old `RSR_MagOut`). | Unhook snap. |
| 3. New box on | Take a box from the belt pouch (the "Grab ammo with" button, as for magazines); bring its top to the latch block under the receiver, push up. | It seats when within a few units of the seat (as `RSR_Seated`); the tab sticks out of its mouth. | Latch click; the counter refills (`RSQ_Fill_Machinegun`). |
| 4. Belt up | Pinch the **starter tab** (6.5 x 3, the brightest thing on the belt), lift it up and across. | The belt's 16 links follow a path from the box mouth to the hand (frames 5 to 7, or a ramp of the path). | Links rattle. |
| 5. Belt in the tray | Lay the tab across the tray, the first round against the feed pawl stop. | Snaps into the tray when close (the belt's `fed` pose). | A soft clack. |
| 6. Cover down | Palm on the cover, push down. | Cover follows back to 0; locks below 5 degrees. | Heavy slam. |
| 7. Charge | Hook the **charging handle** (right side, 2.8 units across, 25 from the grip), pull back 12 units, push it home. | Handle and bolt follow (ramp); at the back the bolt stays back (open bolt: the gun is ready). | Ratchet, then the click of the sear. |
| L1. Launcher open | Hold the tube (7 across), off trigger as the latch, push forward. | The tube slides 11 forward (ramp, 6 frames); a spent case drops. | As today (`rsr_m203.zs`). |
| L2. Round in | Take a 40 mm round from the pouch, nose into the breech, push. | The round follows into the tube (frames 12-13). | Load sound. |
| L3. Launcher shut | Pull the tube back. | It locks under 6% of its travel. | Close clunk. |

Seeing it: the box and belt work is on the gun's LEFT, out of sight from the usual right-hand view (VRCHECK.md, sight
table); in VR the player rolls the gun to the right to load it, as real gunners do, so a slight automatic roll while
the cover is up would help. The launcher is held from below and is worked by feel: its steps want clear clicks.

What makes it feel natural: every step is a part that **follows the hand** (no canned animation), each part has a
clear grab point that is bigger than 2 cm and bright or shaped to be found by feel, and steps can be done in any order
that a real gun allows (top up the belt without changing the box, charge without reloading). The counters stay as they
are: the box is the magazine, the belt in the tray is what makes the gun able to fire (a "belt seated" flag).

## Looks

Flat colours, a dozen of them, as the series' voxels: near-black body (47), steel (68), grey grip, pixel camo on the
box in four flat colours like the old pouch's camo, brass rounds with green tips, a bright tab, worn steel where parts
rub (tray, bolt, latch). Whole cubes for the bodies, half and quarter cubes for edges, ribs, screws and sights.

## Not done yet

- **Not wired into BD22 VR Reloaded.** The files load in QuestZDoom 17.3 (an actor, layers by SurfaceSkin, the ZScript
  numbers compile), but the Machinegun's states and the hand reload (`zscript/rsr/`) were not changed: the MODELDEF here
  is a sketch, and the layer frames would need the reload code to pick them from the hand.
- **Hands.** The gloves in `hands.py` are for pictures. The series' fitted hand (`fbx_hv_Machinegun_R.md3`) was not
  placed on the new gun: its HUD placement needs a step that was not found (see docs/SUGGESTIONS.md).
- **Timing.** Poses and in-betweens have no timing; the film runs every step at one speed.
- **The belt shows 16 pieces.** The rest of the 100 rounds are implied inside the box.
- **Old animation frames.** The old model's 36 frames (ready, fire, alt-fire, reload) are mapped only roughly onto the
  new poses in the sketch.
- **The ZScript numbers are in the MD3's frame**, not yet in the controller's frame through the MODELDEF placement.
