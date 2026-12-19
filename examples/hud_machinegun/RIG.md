# HUD Machinegun: parts, pivots and ranges (written by make.py)

Units are game units in the design frame (x = butt to muzzle, y = left, z = up, bore at y = z = 0).
Hinge angles: right-hand rule about the axis. Poses (MD3 frames, in order): 0 idle, 1 fire, 2 cover_open, 3 old_belt_out, 4 box_out, 5 box_coming_in, 6 box_in, 7 belt_lifted, 8 belt_in_tray, 9 cover_closed, 10 handle_back, 11 handle_home, 12 gl_open, 13 gl_round_in, 14 gl_loaded, 15 gl_closed, 16 barrel_change, 17 handle_folded.

| Part | Moves | Pivot (x, y, z) | Axis | Range | Parent | Note |
| --- | --- | --- | --- | --- | --- | --- |
| receiver | fixed |  |  |  |  | the root: everything hangs off it |
| stock | fixed |  |  |  | receiver |  |
| pistol_grip | fixed |  |  |  | receiver | the main hand |
| barrel | slide |  | (1, 0, 0) | 0 to 30 units | receiver | quick-change barrel: unlocks and slides forward |
| ammo_box | free | (43, 2, -10.25) |  |  |  | detachable: unhooks at its front latch, drops down and out |
| bolt | slide |  | (-1, 0, 0) | 0 to 12 units | receiver | open bolt: held back when cocked |
| feed_tray | fixed |  |  |  | receiver | under the cover; the belt lies on it |
| trigger | hinge | (34.25, 0, -5) | (0, 1, 0) | 0 to 10 deg | receiver | pulled: swings back about its top |
| trigger_guard | fixed |  |  |  | receiver |  |
| gl_guard | fixed |  |  |  | gl_mount |  |
| feed_cover | hinge | (48, 0, 4.5) | (0, 1, 0) | 0 to 80 deg | receiver | hinged at its front; the latch at the back is the grab point; opens rear end up |
| rear_sight | fixed |  |  |  | feed_cover | rides on the cover |
| charging_handle | slide |  | (-1, 0, 0) | 0 to 12 units | receiver | right side; pulled back to rack, then forward |
| handguard | fixed |  |  |  | receiver | the off hand rests here |
| gl_mount | fixed |  |  |  | handguard | launcher breech block, rail mount |
| gl_tube | slide |  | (1, 0, 0) | 0 to 11 units | gl_mount | slides forward to open the breech (M203) |
| front_sight | fixed |  |  |  | barrel |  |
| carry_handle | hinge | (58.75, 1, 4) | (1, 0, 0) | -90 to 0 deg | barrel | folds down to the left, out of the sight line; the barrel-change grab point |
| gl_sight_base | fixed |  |  |  | handguard |  |
| gl_sight | hinge | (64, 4, -1.5) | (1, 0, 0) | -90 to 0 deg | gl_sight_base | leaf sight: lies along the gun, flips out sideways to stand up for a lob |
| gl_trigger | hinge | (54.25, 0, -9.5) | (0, 1, 0) | 0 to 14 deg | gl_mount |  |
| belt_tab | free | (42.5, -2.375, 3) |  |  |  | the starter tab: what the hand pinches to lift the belt into the tray |
| belt_00 | free | (43, 0.25, 3) |  |  |  | round + link 0 from the head; placed along the belt path per pose |
| belt_01 | free | (43, 2, 3) |  |  |  | round + link 1 from the head; placed along the belt path per pose |
| belt_02 | free | (43, 3.75, 3) |  |  |  | round + link 2 from the head; placed along the belt path per pose |
| belt_03 | free | (43, 4.645, 1.814) |  |  |  | round + link 3 from the head; placed along the belt path per pose |
| belt_04 | free | (43, 4.75, 0.081) |  |  |  | round + link 4 from the head; placed along the belt path per pose |
| belt_05 | free | (43, 4.75, -1.669) |  |  |  | round + link 5 from the head; placed along the belt path per pose |
| belt_06 | free | (43, 4.75, -3.419) |  |  |  | round + link 6 from the head; placed along the belt path per pose |
| belt_07 | free | (43, 4.227, -5.045) |  |  |  | round + link 7 from the head; placed along the belt path per pose |
| belt_08 | free | (43, 3.75, -6.683) |  |  |  | round + link 8 from the head; placed along the belt path per pose |
| belt_09 | free | (43, 3.75, -8.433) |  |  |  | round + link 9 from the head; placed along the belt path per pose |
| belt_10 | free | (43, 3.75, -10.183) |  |  |  | round + link 10 from the head; placed along the belt path per pose |
| belt_11 | free | (43, 3.75, -11.933) |  |  |  | round + link 11 from the head; placed along the belt path per pose |
| belt_12 | free | (43, 3.75, -13.683) |  |  |  | round + link 12 from the head; placed along the belt path per pose |
| belt_13 | free | (43, 2.328, -14.178) |  |  |  | round + link 13 from the head; placed along the belt path per pose |
| belt_14 | free | (43, 1.75, -13.083) |  |  |  | round + link 14 from the head; placed along the belt path per pose |
| belt_15 | free | (43, 1.75, -11.333) |  |  |  | round + link 15 from the head; placed along the belt path per pose |
| spent_case | free | (41.5, -4.75, -8.5) |  |  |  | a fired case, falling out under the right side (fire pose only) |
| spent_link | free | (42.5, -4.75, 3) |  |  |  | an empty link, out of the right chute (fire pose only) |
| gl_round | free | (66.5, 0, -9.75) |  |  |  | a 40 mm round: hidden until the hand brings one; loaded = inside the tube |
