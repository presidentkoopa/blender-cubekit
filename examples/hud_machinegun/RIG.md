# HUD Machinegun: parts, pivots and ranges (written by make.py)

Units are game units in the design frame (x = butt to muzzle, y = left, z = up, bore at y = z = 0).
Hinge angles: right-hand rule about the axis. Poses (MD3 frames, in order): 0 idle, 1 fire, 2 cover_open, 3 box_out, 4 box_coming_in, 5 box_in, 6 belt_lifted, 7 belt_in_tray, 8 cover_closed, 9 handle_back, 10 handle_home, 11 gl_open, 12 gl_round_in, 13 gl_loaded, 14 gl_closed.

| Part | Moves | Pivot (x, y, z) | Axis | Range | Parent | Note |
| --- | --- | --- | --- | --- | --- | --- |
| receiver | fixed |  |  |  |  | the root: everything hangs off it |
| stock | fixed |  |  |  | receiver |  |
| pistol_grip | fixed |  |  |  | receiver | the main hand |
| ammo_box | free | (45, 2, -5) |  |  |  | detachable: unhooks at its front latch, drops down and out |
| gl_tube | slide |  | (1, 0, 0) | 0 to 11 units | gl_mount | slides forward to open the breech (M203) |
| bolt | slide |  | (-1, 0, 0) | 0 to 12 units | receiver | open bolt: held back when cocked |
| feed_tray | fixed |  |  |  | receiver | under the cover; the belt lies on it |
| feed_cover | hinge | (48, 0, 4.5) | (0, 1, 0) | 0 to 80 deg | receiver | hinged at its front; the latch at the back is the grab point; opens rear end up |
| charging_handle | slide |  | (-1, 0, 0) | 0 to 12 units | receiver | right side; pulled back to rack, then forward |
| trigger | hinge | (34.25, 0, -5) | (0, 1, 0) | 0 to 14 deg | receiver | pulled: swings back about its top |
| trigger_guard | fixed |  |  |  | receiver |  |
| barrel | slide |  | (1, 0, 0) | 0 to 30 units | receiver | quick-change barrel: unlocks and slides forward |
| rear_sight | fixed |  |  |  | feed_cover | rides on the cover |
| handguard | fixed |  |  |  | receiver | the off hand rests here |
| gl_mount | fixed |  |  |  | handguard | launcher breech block, rail mount |
| front_sight | fixed |  |  |  | barrel |  |
| carry_handle | hinge | (58.75, 0, 4) | (0, 1, 0) | -95 to 0 deg | barrel | folds down along the barrel; the barrel-change grab point |
| gl_guard | fixed |  |  |  | gl_mount |  |
| gl_trigger | hinge | (54.25, 0, -9.5) | (0, 1, 0) | 0 to 14 deg | gl_mount |  |
| belt_tab | free | (0, 0, 0) |  |  |  | the starter tab: what the hand pinches to lift the belt into the tray |
| belt_00 | free | (0, 0, 0) |  |  |  | round + link 0 from the head; placed along the belt path per pose |
| belt_01 | free | (0, 0, 0) |  |  |  | round + link 1 from the head; placed along the belt path per pose |
| belt_02 | free | (0, 0, 0) |  |  |  | round + link 2 from the head; placed along the belt path per pose |
| belt_03 | free | (0, 0, 0) |  |  |  | round + link 3 from the head; placed along the belt path per pose |
| belt_04 | free | (0, 0, 0) |  |  |  | round + link 4 from the head; placed along the belt path per pose |
| belt_05 | free | (0, 0, 0) |  |  |  | round + link 5 from the head; placed along the belt path per pose |
| belt_06 | free | (0, 0, 0) |  |  |  | round + link 6 from the head; placed along the belt path per pose |
| belt_07 | free | (0, 0, 0) |  |  |  | round + link 7 from the head; placed along the belt path per pose |
| belt_08 | free | (0, 0, 0) |  |  |  | round + link 8 from the head; placed along the belt path per pose |
| belt_09 | free | (0, 0, 0) |  |  |  | round + link 9 from the head; placed along the belt path per pose |
| belt_10 | free | (0, 0, 0) |  |  |  | round + link 10 from the head; placed along the belt path per pose |
| belt_11 | free | (0, 0, 0) |  |  |  | round + link 11 from the head; placed along the belt path per pose |
| belt_12 | free | (0, 0, 0) |  |  |  | round + link 12 from the head; placed along the belt path per pose |
| belt_13 | free | (0, 0, 0) |  |  |  | round + link 13 from the head; placed along the belt path per pose |
| belt_14 | free | (0, 0, 0) |  |  |  | round + link 14 from the head; placed along the belt path per pose |
| belt_15 | free | (0, 0, 0) |  |  |  | round + link 15 from the head; placed along the belt path per pose |
| gl_round | free | (0, 0, 0) |  |  |  | a 40 mm round: hidden until the hand brings one; loaded = inside the tube |
