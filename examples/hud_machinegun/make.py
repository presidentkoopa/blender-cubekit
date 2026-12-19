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
import forge_vrcheck as vc               # noqa: E402

REF = '/home/claude/rsq_brutaldoom_reloaded/src/models/bd/Machinegun'
REF_TILT = 34.6          # the old model lies tilted 34.6 degrees nose down in its file
# our frame -> the old model's frame: lift the bore to the old bore height, then tilt as the old file
# and mirror y: in the old file the gun's LEFT side (where the box hangs) is -y (its MODELDEF mirrors with Scale -1)
MIRROR_Y = np.diag([1.0, -1.0, 1.0, 1.0])
TO_GAME = mat_rotate((0, 1, 0), REF_TILT, (0, 0, 0)) @ mat_translate((0.0, 0.0, 1.5)) @ MIRROR_Y

VIEWS = [(0, 0, 'right side'), (180, 0, 'left side'), (0, 90, 'top'), (-35, 22, 'player view (behind, right)'),
         (145, 25, 'front left, above'), (35, -25, 'front right, below')]
POSE_VIEW = (235, 40)    # behind-left, above: the cover, the tray, the belt and the box all show


def ref_tris():
    m = md3io.read_md3(open(os.path.join(REF, 'Machinegun.md3'), 'rb').read())
    tex = Image.open(os.path.join(REF, 'Machinegun.png'))
    a = math.radians(REF_TILT)
    ca, sa = math.cos(a), math.sin(a)

    def rot(p):
        x, y, z = p
        return (x * ca - z * sa, -y, x * sa + z * ca - 1.5)      # the old file's -y is the gun's left: our +y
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
    focus = [[t for t in s if t[4].startswith(('feed_', 'belt', 'ammo_box', 'charging'))] for s in sets]
    b = fr.frame_bounds(focus, *POSE_VIEW, pad=0.12)
    items = [(fr.render(s, POSE_VIEW[0], POSE_VIEW[1], 360, bounds=b), n) for s, (n, _) in zip(sets, P)
             if not n.startswith('gl_')]
    fr.sheet(items, 4, 'HUD Machinegun %s: the belt reload, pose by pose (behind left, above)' % tag).save(
        os.path.join(rdir, tag + '_poses.png'))
    glv = (152, 14)
    gsets = [(s, n) for s, (n, _) in zip(sets, P) if n.startswith('gl_') or n == 'idle']
    focus = [[t for t in s if t[4].startswith('gl_')] for s, _ in gsets]
    b = fr.frame_bounds(focus, *glv, pad=0.1, aspect=0.6)
    items = [(fr.render(s, glv[0], glv[1], 480, bounds=b, aspect=0.6), n) for s, n in gsets]
    fr.sheet(items, 3, 'HUD Machinegun %s: the launcher, pose by pose (left, front)' % tag).save(
        os.path.join(rdir, tag + '_gl.png'))
    rt = ref_tris()
    b = fr.frame_bounds([rt, idle], 0, 0, aspect=0.5)
    items = [(fr.render(rt, 0, 0, 640, bounds=b, aspect=0.5), 'old Machinegun.md3 (BD22)'),
             (fr.render(idle, 0, 0, 640, bounds=b, aspect=0.5), 'CubeKit HUD Machinegun'),
             ]
    b2 = fr.frame_bounds([rt, idle], -35, 22, aspect=0.5)
    items += [(fr.render(rt, -35, 22, 640, bounds=b2, aspect=0.5), 'old, player view'),
              (fr.render(idle, -35, 22, 640, bounds=b2, aspect=0.5), 'CubeKit, player view')]
    fr.sheet(items, 2, 'beside the old model, same scale').save(os.path.join(rdir, tag + '_beside.png'))
    fr.render(idle, -30, 18, 900, aspect=0.6).save(os.path.join(rdir, tag + '_hero.png'))
    files = forge_md3.export(rig, P, os.path.join(HERE, 'export'), 'machinegun_hud', xform=TO_GAME, groups=mg.GROUPS)
    # read the written MD3 back and draw it in the game's frame next to the old model: checks the exporter
    out = md3io.read_md3(open(os.path.join(HERE, 'export', 'machinegun_hud.md3'), 'rb').read())
    skin = Image.open(os.path.join(HERE, 'export', 'machinegun_hud.png'))
    old = md3io.read_md3(open(os.path.join(REF, 'Machinegun.md3'), 'rb').read())
    oldt = fr.md3_tris(old, 0, Image.open(os.path.join(REF, 'Machinegun.png')))
    names = [n for n, _ in P]
    items = [(fr.render(oldt, -35, 22, 420), 'old Machinegun.md3 frame 0 (game frame)')]
    for fn in ('idle', 'box_out', 'belt_lifted', 'gl_round_in', 'handle_back'):
        items.append((fr.render(fr.md3_tris(out, names.index(fn), skin), -35, 22, 420), 'exported MD3 frame %d %s' % (names.index(fn), fn)))
    fr.sheet(items, 3, 'exported machinegun_hud.md3 read back (game frame, as MODELDEF sees it)').save(
        os.path.join(rdir, tag + '_export_check.png'))
    # hand-driven parts: one MD3 each, a frame per step along the range (for a PSprite layer per part)
    ed = os.path.join(HERE, 'export', 'ramps')
    forge_md3.export_ramp(rig, 'feed_cover', [i * 10.0 for i in range(9)], ed, 'machinegun_hud', TO_GAME,
                          with_children=('rear_sight',))
    forge_md3.export_ramp(rig, 'charging_handle', [i * 2.0 for i in range(7)], ed, 'machinegun_hud', TO_GAME)
    forge_md3.export_ramp(rig, 'bolt', [i * 2.0 for i in range(7)], ed, 'machinegun_hud', TO_GAME)
    forge_md3.export_ramp(rig, 'gl_tube', [i * mg.GL_TRAVEL / 5 for i in range(6)], ed, 'machinegun_hud', TO_GAME)
    forge_md3.export_ramp(rig, 'trigger', [0.0, 5.0, 10.0], ed, 'machinegun_hud', TO_GAME)
    forge_md3.export_ramp(rig, 'ammo_box', [mg.box_out_mat(i / 6) for i in range(7)], ed, 'machinegun_hud', TO_GAME)
    # the belt as one sub-assembly, a frame per step of the lift: fresh box -> lifted -> in the tray (tweened)
    import forge_rig
    pd = dict(P)
    belt = ['belt_tab'] + ['belt_%02d' % i for i in range(mg.BELT_LINKS)]
    steps = [('lift%d' % k, forge_rig.tween(rig, pd['box_in'], pd['belt_lifted'], k / 4)) for k in range(4)] + \
            [('lay%d' % k, forge_rig.tween(rig, pd['belt_lifted'], pd['belt_in_tray'], k / 4)) for k in range(5)]
    for _, p in steps:
        p['_hide'] = [h for h in p.get('_hide', []) if h != 'belt_tab']
    forge_md3.export(rig, steps, ed, 'machinegun_hud_belt_ramp', TO_GAME, per_part=False, only=belt)
    # MODELDEF for layers: one MD3, each layer showing only its parts (SurfaceSkin clear), as MODELDEF.rsr does
    place = ['Scale -1.0 1.0 1.0', 'Offset -0.612 -3.967 0.0', 'ZOffset -2.037', 'AngleOffset 3.854',
             'PitchOffset 3.363', 'RollOffset 10.974', 'NoInterpolation']
    names = [n for n, _ in P]
    moving = ['feed_cover', 'rear_sight', 'ammo_box', 'belt_tab'] + ['belt_%02d' % i for i in range(mg.BELT_LINKS)] + \
             ['charging_handle', 'bolt', 'gl_tube', 'gl_round']
    gun = [p for p in rig.order if p not in moving]
    L = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ'
    layers = [('RQMG', gun, [('A', 0), ('B', names.index('fire'))]),
              ('RQMC', ['feed_cover', 'rear_sight'], [(L[i], k) for i, k in enumerate(
                  [names.index(n) for n in ('idle', 'cover_open')])]),
              ('RQMB', ['ammo_box', 'belt_tab'] + ['belt_%02d' % i for i in range(mg.BELT_LINKS)], [(L[i], k) for i, k in enumerate(
                  [names.index(n) for n in ('idle', 'box_out', 'box_coming_in', 'box_in', 'belt_lifted', 'belt_in_tray')])]),
              ('RQMH', ['charging_handle', 'bolt'], [(L[i], k) for i, k in enumerate(
                  [names.index(n) for n in ('idle', 'handle_back')])]),
              ('RQMT', ['gl_tube', 'gl_round'], [(L[i], k) for i, k in enumerate(
                  [names.index(n) for n in ('idle', 'gl_open', 'gl_round_in', 'gl_loaded')])])]
    with open(os.path.join(HERE, 'export', 'MODELDEF.layers.txt'), 'w') as fh:
        fh.write(forge_md3.modeldef(rig, 'Machinegun', 'models/bd/Machinegun_hud', 'machinegun_hud', place, layers,
                                    groups=mg.GROUPS))
    # one design, two models: the world pickup as a voxel (one whole cube = one voxel), forge_kvx
    import forge_kvx
    forge_kvx.write(mg.build(), os.path.join(HERE, 'export', 'machinegun_pickup.kvx'), unit=1.0)
    forge_kvx.write(mg.build(), os.path.join(HERE, 'export', 'machinegun_pickup_flat.kvx'), unit=1.0, depth=5)  # pack-like
    grabs = {'pistol_grip': 'main hand (always)', 'trigger': 'main index finger (button)',
             'handguard': 'off hand, steadying', 'feed_cover': 'off hand: thumb under the latch at the back, lift',
             'ammo_box': 'off hand: whole hand round the box', 'belt_tab': 'off hand: pinch the starter tab',
             'charging_handle': 'off hand: hook and pull back', 'gl_tube': 'off hand round the tube: push forward',
             'gl_round': 'off hand: a 40 mm round from the belt pouch', 'carry_handle': 'off hand (barrel change)'}
    travels = {'carry_handle': ('idle', 'barrel_change'), 'feed_cover': ('idle', 'cover_open'), 'ammo_box': ('idle', 'box_out'),
               'belt_tab': ('box_in', 'belt_in_tray'), 'charging_handle': ('idle', 'handle_back'),
               'gl_tube': ('idle', 'gl_open'), 'gl_round': ('gl_round_in', 'gl_loaded')}
    import hands
    hands.register(rig)
    sight = ['| Step | Hand on | Seen from behind-right (player) | Seen from behind-left |', '| --- | --- | --- | --- |']
    for n, _ in P:
        if n not in rig.grabs:
            continue
        r = [vc.sight_check(rig, pd[n], n, v) for v in ((-35, 25), (215, 35))]
        txt = ['yes' if ok else 'no: behind %s' % prt for prt, ok in r]
        sight.append('| %s | %s | %s | %s |' % (n, rig.grabs[n][0], txt[0], txt[1]))
    with open(os.path.join(HERE, 'export', 'rsq_mghud_geo.zs'), 'w') as fh:
        fh.write(forge_md3.zscript_geo(rig, 'RSQ_MGHudGeo', TO_GAME, source='examples/hud_machinegun (CubeKit)', ramps={
            'feed_cover': (9, 0.0, 10.0), 'charging_handle': (7, 0.0, 2.0), 'bolt': (7, 0.0, 2.0),
            'gl_tube': (6, 0.0, mg.GL_TRAVEL / 5), 'trigger': (3, 0.0, 5.0)}))
    with open(os.path.join(HERE, 'VRCHECK.md'), 'w') as fh:
        fh.write('# HUD Machinegun: VR grab check (written by make.py with forge_vrcheck.py)\n\n'
                 'One unit = about 1 cm (the gun is ~100 units, a real M249 ~1 m). Travel: the part centre between '
                 'the two poses named in make.py, and its direction in the design frame (x muzzle, y left, z up).'
                 '\n\n' + vc.report(rig, grabs, 'pistol_grip', travels, pd) + '\n\n'
                 '## Can the player see where the hand goes? (forge_vrcheck.sight_check)\n\n'
                 'The off hand\'s grab point (hands.py, as rig grab points) in each step, looked at from the usual '
                 'places. "no" is not a fault by itself (a hand finds the launcher tube by feel, and the player can '
                 'turn the gun), but every "no" is a step to give a sound or a haptic click.\n\n'
                 + '\n'.join(sight) + '\n')
    # parts through parts, every pose (forge_rig.collisions)
    import forge_rig
    if not CHECK:
        return finish(rig, P, tag, t0)
    S = mg.solids(rig)
    lines = []
    for n, p in P:
        h = forge_rig.collisions_fast(rig, p, S, ignore=mg.NESTED)
        lines.append('| %s | %s |' % (n, ', '.join('%s / %s (%d)' % (a, b, k) for (a, b), k in sorted(h.items())) or 'none'))
    # and the in-betweens: every step of the reload film, swept in quarters
    pd = dict(P)
    sweep = []
    prev = None
    for name, _ in mg.TIMELINE:
        if prev is not None and prev != name:
            for k in (1, 2, 3):
                f = inbetween(rig, pd[prev], pd[name], k / 4)
                h = forge_rig.collisions_fast(rig, f, S, ignore=mg.NESTED)
                if h:
                    sweep.append('| %s -> %s, %d/4 | %s |' % (prev, name, k, ', '.join(
                        '%s / %s (%d)' % (a, b, n) for (a, b), n in sorted(h.items()))))
        prev = name
    lines.append('')
    lines.append('In-betweens (the film\'s own, make.inbetween: each step swept at 1/4, 2/4, 3/4):')
    lines.append('')
    lines.append('| Between | Hits |')
    lines.append('| --- | --- |')
    lines += sweep or ['| all | none |']
    with open(os.path.join(HERE, 'COLLISIONS.md'), 'w') as fh:
        fh.write('# HUD Machinegun: parts through parts, per pose (written by make.py with forge_rig.collisions)\n\n'
                 'Face samples every 0.5 units pushed 0.2 inward; a sample inside another part is a hit. Parts built to '
                 'nest (belt in box, round in tube, belt pieces side by side) are left out (machinegun.NESTED).\n\n'
                 '| Pose | Hits |\n| --- | --- |\n' + '\n'.join(lines) + '\n')
    finish(rig, P, tag, t0)


def finish(rig, P, tag, t0):
    with open(os.path.join(HERE, 'RIG.md'), 'w') as fh:
        fh.write('# HUD Machinegun: parts, pivots and ranges (written by make.py)\n\n'
                 'Units are game units in the design frame (x = butt to muzzle, y = left, z = up, bore at y = z = 0).\n'
                 'Hinge angles: right-hand rule about the axis. Poses (MD3 frames, in order): %s.\n\n'
                 % ', '.join('%d %s' % (i, n) for i, (n, _) in enumerate(P)))
        fh.write(rig.table() + '\n')
    faces = sum(len(v) for v in rig.parts.values())
    print('%s: %d parts, %d faces, %d poses, %.1fs' % (tag, len(rig.order), faces, len(P), time.time() - t0))


def inbetween(rig, a, b, t):
    """A frame part way from pose a to pose b: forge_rig.tween, and when the belt changes lie, the belt blended by its
    PATH (forge_chain.blend_paths) so it stays one belt, the box's move slerped."""
    import forge_rig
    import forge_chain
    f = forge_rig.tween(rig, a, b, t)
    ba, bb = a.get('_belt', ('fed', None, 0.0)), b.get('_belt', ('fed', None, 0.0))
    same = ba[0] == bb[0] and abs(ba[2] - bb[2]) < 1e-9 and (
        (ba[1] is None and bb[1] is None) or (ba[1] is not None and bb[1] is not None and np.allclose(ba[1], bb[1])))
    if not same:
        path = forge_chain.blend_paths(mg.belt_path3d(ba[0]), mg.belt_path3d(bb[0]), t, align='tail')
        ma = ba[1] if ba[1] is not None else np.eye(4)
        mb = bb[1] if bb[1] is not None else np.eye(4)
        box = forge_rig.blend_mats(ma, mb, t, rig.joints['ammo_box'].pivot)
        mg.belt_pose_from_path(f, path, box, ba[2] + (bb[2] - ba[2]) * t)
    return f


def film(rig, P, tag, size=360):
    """The whole reload with in-betweens (forge_rig.tween) as an animated GIF: belt steps seen from behind-left
    above, launcher steps from the right. Also the frames as one MD3 (export/anim/), for an engine test."""
    import forge_rig
    pd = dict(P)
    frames = []
    prev = None
    for name, n in mg.TIMELINE:
        cur = pd[name]
        if prev is None:
            frames += [(name, cur)] * n
        else:
            for k in range(n):
                f = inbetween(rig, prev, cur, (k + 1) / n)
                frames.append((name, f))
        prev = cur
    belt = [f for f in frames if not f[0].startswith('gl_')]
    gl = [f for f in frames if f[0].startswith('gl_')]
    sets_b = [rig.pose_tris(p) for _, p in belt]
    sets_g = [rig.pose_tris(p) for _, p in gl]
    fb = fr.frame_bounds([[t for t in s if t[4].startswith(('feed_', 'belt', 'ammo_box', 'charging'))]
                          for s in sets_b], *POSE_VIEW, pad=0.12)
    glv = (152, 14)
    fg = fr.frame_bounds([[t for t in s if t[4].startswith('gl_')] for s in sets_g], *glv, pad=0.1)
    imgs = [fr.label(fr.render(s, POSE_VIEW[0], POSE_VIEW[1], size, bounds=fb), n) for s, (n, _) in zip(sets_b, belt)]
    imgs += [fr.label(fr.render(s, glv[0], glv[1], size, bounds=fg), n) for s, (n, _) in zip(sets_g, gl)]
    imgs = [im.convert('P', palette=Image.ADAPTIVE, colors=128) for im in imgs]
    imgs[0].save(os.path.join(HERE, 'renders', tag + '_reload.gif'), save_all=True, append_images=imgs[1:],
                 duration=110, loop=0, optimize=True)
    forge_md3.export(rig, frames, os.path.join(HERE, 'export', 'anim'), 'machinegun_hud_reload', xform=TO_GAME,
                     per_part=False, groups=mg.GROUPS)
    print('film: %d frames' % len(frames))


CHECK = '--nocheck' not in sys.argv     # the collision check (forge_rig.collisions_fast, ~10 s): on by default

if __name__ == '__main__':
    main(*([a for a in sys.argv[1:] if not a.startswith('--')][:1] or ['iter']))
    if '--film' in sys.argv:
        film(mg.machinegun_rig(), mg.poses(), ([a for a in sys.argv[1:] if not a.startswith('--')][:1] or ['iter'])[0])
