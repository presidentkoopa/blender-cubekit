# An exploded view of the HUD Machinegun (forge_rig.exploded): every part pulled off along a direction that shows
# what it is, to show the model is fully separable. renders/<tag>_exploded.png.
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, '..', '..'))
import forge_render as fr      # noqa: E402
import forge_rig as R          # noqa: E402
import machinegun as mg        # noqa: E402

LIFT = {'feed_cover': (0, 0, 14), 'rear_sight': (0, 0, 20), 'ammo_box': (0, 8, -16), 'stock': (-14, 0, 0),
        'pistol_grip': (-4, 0, -12), 'trigger': (0, -10, -6), 'trigger_guard': (0, -6, -9), 'charging_handle': (0, -14, 0),
        'bolt': (-6, -9, -4), 'barrel': (16, 0, 6), 'front_sight': (22, 0, 14), 'carry_handle': (10, 0, 16),
        'handguard': (8, 0, -2), 'feed_tray': (0, 0, 7), 'gl_mount': (8, 0, -10), 'gl_tube': (22, 0, -18),
        'gl_guard': (2, 0, -20), 'gl_trigger': (2, -6, -22), 'gl_sight_base': (10, 8, -4), 'gl_sight': (10, 13, -2),
        'belt_tab': (0, 10, 14)}
LIFT.update({'belt_%02d' % i: (0, 10, 8) for i in range(mg.BELT_LINKS)})


def main(tag='exploded'):
    rig = mg.machinegun_rig()
    base = dict(dict(mg.poses())['belt_in_tray'])
    base['_hide'] = ['spent_case', 'spent_link', 'gl_round']
    t = rig.pose_tris(R.exploded(rig, base, spread=0.0, lift=LIFT))
    fr.sheet([(fr.render(t, -35, 25, 900, aspect=0.75), 'exploded: every part its own piece (41 parts; the 40 mm round '
               'and the spent case and link hidden)'), (fr.render(t, 200, 30, 900, aspect=0.75), 'from the left')],
             1).save(os.path.join(HERE, 'renders', tag + '_exploded.png'))


if __name__ == '__main__':
    main(*(sys.argv[1:2] or ['exploded']))
