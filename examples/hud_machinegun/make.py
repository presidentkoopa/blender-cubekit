# Build the HUD Machinegun, render it (views, reload poses, beside the old model) and export MD3s. No Blender.
#   python3 examples/hud_machinegun/make.py [tag]      -> renders/<tag>_*.png, export/
import math
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, '..', '..'))

import numpy as np                       # noqa: E402
from PIL import Image                    # noqa: E402
import forge_render as fr                # noqa: E402
import forge_md3                         # noqa: E402
import md3io                             # noqa: E402
from forge_rig import mat_rotate, mat_translate   # noqa: E402
import machinegun as mg                  # noqa: E402

REF = '/home/claude/rsq_brutaldoom_reloaded/src/models/bd/Machinegun'
REF_TILT = 34.6          # the old model lies tilted 34.6 degrees nose down in its file
# our frame -> the old model's frame: lift the bore to the old bore height, then tilt as the old file
TO_GAME = mat_rotate((0, 1, 0), REF_TILT, (0, 0, 0)) @ mat_translate((0.0, 0.0, 1.5))

VIEWS = [(0, 0, 'right side'), (180, 0, 'left side'), (0, 90, 'top'), (-35, 22, 'player view (behind, right)'),
         (145, 25, 'front left, above'), (35, -25, 'front right, below')]
POSE_VIEW = (200, 28)    # behind-left, above: the cover, the tray, the belt and the box all show


def ref_tris():
    m = md3io.read_md3(open(os.path.join(REF, 'Machinegun.md3'), 'rb').read())
    tex = Image.open(os.path.join(REF, 'Machinegun.png'))
    a = math.radians(REF_TILT)
    ca, sa = math.cos(a), math.sin(a)

    def rot(p):
        x, y, z = p
        return (x * ca - z * sa, y, x * sa + z * ca - 1.5)
    return [(rot(t[0]), rot(t[1]), rot(t[2]), t[3], t[4]) for t in fr.md3_tris(m, 0, tex)]


def main(tag='iter'):
    t0 = time.time()
    rdir = os.path.join(HERE, 'renders')
    os.makedirs(rdir, exist_ok=True)
    rig = mg.machinegun_rig()
    P = mg.poses()
    idle = rig.pose_tris(P[0][1])
    items = [(fr.render(idle, y, p, 480), c) for y, p, c in VIEWS]
    fr.sheet(items, 3, 'HUD Machinegun %s: views (idle)' % tag).save(os.path.join(rdir, tag + '_views.png'))
    sets = [rig.pose_tris(p) for _, p in P]
    b = fr.frame_bounds(sets, *POSE_VIEW)
    items = [(fr.render(s, POSE_VIEW[0], POSE_VIEW[1], 360, bounds=b), n) for s, (n, _) in zip(sets, P)]
    fr.sheet(items, 5, 'HUD Machinegun %s: the reload, pose by pose' % tag).save(os.path.join(rdir, tag + '_poses.png'))
    rt = ref_tris()
    b = fr.frame_bounds([rt, idle], 0, 0, aspect=0.5)
    items = [(fr.render(rt, 0, 0, 640, bounds=b, aspect=0.5), 'old Machinegun.md3 (BD22)'),
             (fr.render(idle, 0, 0, 640, bounds=b, aspect=0.5), 'CubeKit HUD Machinegun'),
             ]
    b2 = fr.frame_bounds([rt, idle], -35, 22, aspect=0.5)
    items += [(fr.render(rt, -35, 22, 640, bounds=b2, aspect=0.5), 'old, player view'),
              (fr.render(idle, -35, 22, 640, bounds=b2, aspect=0.5), 'CubeKit, player view')]
    fr.sheet(items, 2, 'beside the old model, same scale').save(os.path.join(rdir, tag + '_beside.png'))
    files = forge_md3.export(rig, P, os.path.join(HERE, 'export'), 'machinegun_hud', xform=TO_GAME)
    with open(os.path.join(HERE, 'RIG.md'), 'w') as fh:
        fh.write('# HUD Machinegun: parts, pivots and ranges (written by make.py)\n\n'
                 'Units are game units in the design frame (x = butt to muzzle, y = left, z = up, bore at y = z = 0).\n'
                 'Hinge angles: right-hand rule about the axis. Poses (MD3 frames, in order): %s.\n\n'
                 % ', '.join('%d %s' % (i, n) for i, (n, _) in enumerate(P)))
        fh.write(rig.table() + '\n')
    faces = sum(len(v) for v in rig.parts.values())
    print('%s: %d parts, %d faces, %d poses, %.1fs' % (tag, len(rig.order), faces, len(P), time.time() - t0))


if __name__ == '__main__':
    main(*(sys.argv[1:2] or ['iter']))
