# Blocky CubeKit gloves to show WHERE a hand goes in each reload step (not exported with the gun; a check and a
# picture for the owner). One template hand, cupped, palm down (-z), fingers toward +x, thumb toward +y (a LEFT
# hand: the off hand); the main (right) hand is the same mirrored. Placed per pose at the part it works.
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..'))
import forge                                                    # noqa: E402
from forge_rig import mat_rotate, mat_translate                 # noqa: E402
import machinegun as mg                                         # noqa: E402

GLOVE = (58, 56, 50)
KNUCKLE = (78, 76, 66)
SLEEVE = (72, 84, 52)


def hand_model():
    m = forge.Model('hand')
    m.part = 'hand'
    m.box(-3.0, 3.0, -3.5, 3.5, 0.0, 2.0, GLOVE, size=0.5, edge=0.25, bevel=0.5)            # palm
    for i in range(4):                                                                    # fingers, curled down
        y0 = -3.5 + i * 1.75
        m.box(3.0, 6.0, y0 + 0.1, y0 + 1.6, 0.25, 1.75, GLOVE, size=0.25)
        m.box(5.25, 6.75, y0 + 0.1, y0 + 1.6, -2.5, 0.5, GLOVE, size=0.25)
        m.box(3.5, 4.5, y0 + 0.35, y0 + 1.35, 1.75, 2.0, KNUCKLE, size=0.25)              # knuckle pads
    m.box(-1.5, 2.0, 3.5, 5.0, 0.0, 1.5, GLOVE, size=0.25)                                # thumb
    m.box(1.5, 3.25, 4.25, 5.5, -1.5, 0.75, GLOVE, size=0.25)
    m.box(-7.0, -3.0, -3.0, 3.0, -0.25, 2.25, SLEEVE, size=0.5, edge=0.25)               # cuff
    return m


def mirror_y():
    return np.diag([1.0, -1.0, 1.0, 1.0])


def at(p, yaw=0.0, pitch=0.0, roll=0.0):
    """Hand placed with its palm centre at p, turned yaw about z, then pitch about y, then roll about x."""
    return (mat_translate(p) @ mat_rotate((0, 0, 1), yaw) @ mat_rotate((0, 1, 0), pitch) @ mat_rotate((1, 0, 0), roll))


# the main (right) hand: palm on the grip's right side, fingers round its front, thumb over the top
MAIN = at((24.0, -1.75, -10.0), roll=90)

# the off (left) hand per pose: the part it holds and where, in that part's REST frame (so it follows the part):
# (part, palm centre, yaw, pitch, roll). Roll 0: palm down; 90: palm toward +y; -90: palm toward -y; 180: palm up.
TAB = None      # filled from the rig: the starter tab's centre


def grabs(rig):
    tab = np.array(rig.joints['belt_tab'].pivot)
    rnd = np.array(rig.joints['gl_round'].pivot)
    return {
        'idle': ('handguard', (70.0, 3.9, -3.0), 0, 0, -90),
        'fire': ('handguard', (70.0, 3.9, -3.0), 0, 0, -90),
        'handle_folded': ('handguard', (70.0, 3.9, -3.0), 0, 0, -90),
        'cover_open': ('feed_cover', (21.5, 0.0, 6.0), 0, 0, 0),
        'old_belt_out': ('belt_00', tuple(np.array(rig.joints['belt_00'].pivot) + (-4.5, 0.0, 1.5)), 0, 0, 0),
        'box_out': ('ammo_box', (43.0, mg.BOX[3] + 0.25, -10.5), 0, 0, -90),
        'box_coming_in': ('ammo_box', (43.0, mg.BOX[3] + 0.25, -10.5), 0, 0, -90),
        'box_in': ('ammo_box', (43.0, mg.BOX[3] + 0.25, -10.5), 0, 0, -90),
        'belt_lifted': ('belt_tab', tuple(tab + (-4.5, 0.0, 1.0)), 0, 0, 0),
        'belt_in_tray': ('belt_tab', tuple(tab + (-4.5, 0.0, 1.0)), 0, 0, 0),
        'cover_closed': ('feed_cover', (34.0, 0.0, 6.5), 0, 0, 0),
        'handle_back': ('charging_handle', (46.5, -5.5, -0.25), 0, 0, 90),
        'handle_home': ('charging_handle', (46.5, -5.5, -0.25), 0, 0, 90),
        'gl_open': ('gl_tube', (78.0, 0.0, mg.GL_ZC - mg.GL_R - 0.25), 0, 0, 180),
        'gl_round_in': ('gl_round', tuple(rnd + (-1.0, 2.25, 0.0)), 0, 0, -90),
        'gl_loaded': ('gl_tube', (78.0, 0.0, mg.GL_ZC - mg.GL_R - 0.25), 0, 0, 180),
        'gl_closed': ('gl_tube', (78.0, 0.0, mg.GL_ZC - mg.GL_R - 0.25), 0, 0, 180),
        'barrel_change': ('carry_handle', (51.5, 0.0, 12.75), 0, 0, 0),
    }


def register(rig):
    """The grab points as rig data (forge_rig.grab), one per pose."""
    for name, (part, p, yaw, pitch, roll) in grabs(rig).items():
        rig.grab(name, part, p, yaw, pitch, roll)
    return rig


def off_hand(rig, name, pose):
    if not getattr(rig, 'grabs', None):
        register(rig)
    return rig.grab_mat(name if name in rig.grabs else 'idle', pose)


def add_hands(rig):
    h = hand_model()
    faces = [(p, d, c) for _, p, d, c in h.faces()]
    rig.add_faces('hand_main', faces, MAIN)
    rig.fixed('hand_main', note='the right hand on the pistol grip (picture only)')
    rig.add_faces('hand_off', faces, np.eye(4))
    rig.free('hand_off', note='the left hand, placed per pose at the part it works (picture only)')
    return rig


VIEWS = {'idle': (150, 20), 'cover_open': (215, 30), 'old_belt_out': (215, 35), 'box_out': (215, 25), 'box_in': (215, 30),
         'belt_lifted': (215, 40), 'belt_in_tray': (215, 45), 'cover_closed': (-35, 35), 'handle_back': (-35, 20),
         'gl_open': (-20, -15), 'gl_round_in': (150, 10), 'barrel_change': (-30, 20)}


def sheet(tag):
    """renders/<tag>_hands.png: the reload with hands, each step from where the working hand shows."""
    import forge_render as fr
    rig = add_hands(mg.machinegun_rig())
    P = dict(mg.poses())
    items = []
    for name, (yaw, pitch) in VIEWS.items():
        q = dict(P[name])
        q['hand_off'] = off_hand(rig, name, q)
        t = rig.pose_tris(q)
        foc = [x for x in t if x[4] in ('hand_off', 'receiver', 'ammo_box')]
        b = fr.frame_bounds([foc], yaw, pitch, pad=0.1, aspect=0.75)
        items.append((fr.render(t, yaw, pitch, 440, bounds=b, aspect=0.75), name))
    fr.sheet(items, 4, 'where the hands go (CubeKit gloves, picture only: the right hand on the grip, the left hand on '
                       'the part it works)').save(os.path.join(HERE, 'renders', tag + '_hands.png'))


if __name__ == '__main__':
    sheet(*(sys.argv[1:2] or ['hands']))
