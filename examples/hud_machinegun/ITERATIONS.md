# HUD Machinegun: the iteration log

One entry per pass: what changed, what the pictures showed, what comes next. Times are UTC, 2026-12-19.
Renders: `renders/<iter>_views.png` (six views, idle), `<iter>_poses.png` (the reload, pose by pose),
`<iter>_beside.png` (beside BD22's old Machinegun.md3 at the same scale). Only milestone renders are kept.

| # | Time | Change | What the render showed | Next |
| --- | --- | --- | --- | --- |
| 1 | 14:30 | First build: 37 parts (receiver, feed tray, hinged feed cover, rear/front sight, stock, grip, trigger, guard, charging handle, bolt, handguard, barrel, carry handle, ammo box, launcher mount/guard/trigger/tube, 16 belt links + starter tab, 40 mm round). New in CubeKit: md3io.py, forge_render.py (Blender-free renderer), forge_rig.py (pivots, poses), forge_md3.py (MD3 export). 15 poses. | Reads as the gun; reload poses work. But 80 000 quads, a 43 MB MD3 and 2 minutes a build. Carry handle reads as antlers; belt column sits behind the box mouth. | Merge faces. |
| 2 | 14:36 | forge_mesh.py: same-colour sides merge (whole and quarter level); flat colours (forge.NOISE = 0). Exporter and MD3 writer vectorised. | 7 800 quads, 14 s a build, 3.7 MB MD3; look unchanged. Beside the old model: stock too tall and slab-like, box bigger than the old pouch, launcher should be black, carry handle wrong. | Fix carry handle, box/belt line-up, launcher colour, stock; zoom the pose sheet on the action. |
