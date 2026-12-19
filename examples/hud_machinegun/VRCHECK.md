# HUD Machinegun: VR grab check (written by make.py with forge_vrcheck.py)

One unit = about 1 cm (the gun is ~100 units, a real M249 ~1 m). Travel: the part centre between the two poses named in make.py, and its direction in the design frame (x muzzle, y left, z up).

| Part | Grabbed by | Size (x, y, z) | Middle side | From the grip | Travel | Check |
| --- | --- | --- | --- | --- | --- | --- |
| pistol_grip | main hand (always) | 10.5 x 3.5 x 13.5 | 10.5 | 0.0 |  | ok |
| trigger | main index finger (button) | 1.2 x 0.8 x 3.5 | 1.2 | 9.8 |  | button |
| handguard | off hand, steadying | 27.0 x 7.8 x 5.2 | 7.8 | 45.0 |  | ok |
| feed_cover | off hand: thumb under the latch at the back, lift | 25.5 x 6.0 x 2.8 | 6.0 | 18.9 | 15.8 toward (+0.64, +0.00, +0.77) | ok |
| ammo_box | off hand: whole hand round the box | 9.2 x 8.0 x 10.8 | 9.2 | 17.1 | 16.9 toward (+0.00, +0.46, -0.89) | ok |
| belt_tab | off hand: pinch the starter tab | 6.5 x 3.0 x 1.0 | 3.0 | 22.3 | 8.5 toward (+0.00, -0.85, +0.52) | ok |
| charging_handle | off hand: hook and pull back | 4.5 x 2.5 x 2.8 | 2.8 | 24.8 | 12.0 toward (-1.00, +0.00, +0.00) | ok |
| gl_tube | off hand round the tube: push forward | 28.0 x 7.0 x 7.0 | 7.0 | 51.8 | 11.0 toward (+1.00, +0.00, +0.00) | ok |
| gl_round | off hand: a 40 mm round from the belt pouch | 8.0 x 4.5 x 4.5 | 4.5 | 40.3 | 4.0 toward (+1.00, +0.00, +0.00) | ok |
| carry_handle | off hand (barrel change) | 9.8 x 2.5 x 8.0 | 8.0 | 35.1 | 30.0 toward (+1.00, +0.00, +0.00) | ok |

## Can the player see where the hand goes? (forge_vrcheck.sight_check)

The off hand's grab point (hands.py, as rig grab points) in each step, looked at from the usual places. "no" is not a fault by itself (a hand finds the launcher tube by feel, and the player can turn the gun), but every "no" is a step to give a sound or a haptic click.

| Step | Hand on | Seen from behind-right (player) | Seen from behind-left |
| --- | --- | --- | --- |
| idle | handguard | no: behind barrel | yes |
| fire | handguard | no: behind barrel | yes |
| cover_open | feed_cover | yes | yes |
| old_belt_out | belt_00 | yes | yes |
| box_out | ammo_box | no: behind ammo_box | yes |
| box_coming_in | ammo_box | no: behind trigger_guard | yes |
| box_in | ammo_box | no: behind trigger_guard | yes |
| belt_lifted | belt_tab | yes | yes |
| belt_in_tray | belt_tab | yes | yes |
| cover_closed | feed_cover | yes | yes |
| handle_back | charging_handle | yes | no: behind feed_cover |
| handle_home | charging_handle | yes | no: behind feed_cover |
| gl_open | gl_tube | no: behind gl_tube | no: behind gl_tube |
| gl_round_in | gl_round | no: behind gl_round | yes |
| gl_loaded | gl_tube | no: behind gl_tube | no: behind gl_tube |
| gl_closed | gl_tube | no: behind gl_tube | no: behind gl_tube |
| barrel_change | carry_handle | yes | yes |
| handle_folded | handguard | no: behind barrel | yes |
