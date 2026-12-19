"""run_hud.py - the HUD-model route works with no Blender (2026-12-19). Plain Python + numpy + PIL:

    python tests/run_hud.py

Builds a small hinged model (a box with a lid), checks that merging faces keeps the same surface area, that a hinge
turns the right way and refuses values out of range, that a hidden part draws nothing, that the MD3 written reads back
with one surface per part and one frame per pose, every triangle wound as the engine wants (clockwise seen from
outside: the cross product of its edges points against its normal), also through a mirroring xform, and that the
renderer draws something. Exit 0 = pass."""
import os
import sys
import tempfile

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import forge  # noqa: E402
import forge_md3  # noqa: E402
import forge_mesh  # noqa: E402
import forge_render as fr  # noqa: E402
import md3io  # noqa: E402
from forge_rig import Rig  # noqa: E402

forge.NOISE = 0.0
fails = []


def check(ok, what):
    print(('ok   ' if ok else 'FAIL ') + what)
    if not ok:
        fails.append(what)


def area(faces):
    tot = 0.0
    for f in faces:
        p = np.array(f[1])
        tot += np.linalg.norm(np.cross(p[1] - p[0], p[3] - p[0]))
    return tot


m = forge.Model('crate')
m.part = 'body'
m.box(0, 8, -3, 3, 0, 5, (90, 80, 60), edge=0.5, bevel=0.5)
m.box(1, 7, -2, 2, 1, 6, None, size=0.25, carve=True)
m.part = 'lid'
m.box(0, 8, -3, 3, 5, 6, (120, 60, 40), size=0.5, edge=0.25)
m.screw(4, 0, '+z', (200, 200, 200))

raw, merged = m.faces(), forge_mesh.merged_faces(m)
check(abs(area(raw) - area(merged)) < 1e-6, 'merging keeps the surface area (%.2f)' % area(raw))
check(len(merged) < len(raw), 'merging cuts faces: %d -> %d' % (len(raw), len(merged)))

rig = Rig.from_model(m)
rig.fixed('body')
rig.hinge('lid', (8, 0, 5.5), (0, 1, 0), (0, 100), 'body', 'opens at the back')
z_rest = max(p[2] for _, pts, _, _ in rig.posed_faces({}, only={'lid'}) for p in pts)
z_open = max(p[2] for _, pts, _, _ in rig.posed_faces({'lid': 90}, only={'lid'}) for p in pts)
check(z_open > z_rest + 5, 'a positive hinge angle about +y lifts the part behind the pivot (%.1f -> %.1f)' % (z_rest, z_open))
try:
    rig.posed_faces({'lid': 120})
    check(False, 'a hinge refuses an angle out of its range')
except ValueError:
    check(True, 'a hinge refuses an angle out of its range')
check(not rig.posed_faces({'_hide': ['lid']}, only={'lid'}), 'a hidden part draws nothing')

poses = [('shut', {}), ('open', {'lid': 90}), ('gone', {'_hide': ['lid']})]
for name, xf in (('plain', None), ('mirrored', np.diag([1.0, -1.0, 1.0, 1.0]))):
    d = tempfile.mkdtemp()
    forge_md3.export(rig, poses, d, 'crate', xform=xf)
    back = md3io.read_md3(open(os.path.join(d, 'crate.md3'), 'rb').read())
    check([s['name'] for s in back['surfaces']] == rig.order, '%s: one surface per part' % name)
    check([f['name'] for f in back['frames']] == ['shut', 'open', 'gone'], '%s: one frame per pose' % name)
    data = open(os.path.join(d, 'crate.md3'), 'rb').read()
    bad = 0
    tris = 0
    import struct
    o, = struct.unpack_from('<i', data, 100)
    for _ in range(len(back['surfaces'])):
        sf, snf, nsh, nv, nt, otri, osh, ost, oxyz, send = struct.unpack_from('<10i', data, o + 68)
        T = np.frombuffer(data, '<i4', nt * 3, o + otri).reshape(-1, 3)
        X = np.frombuffer(data, '<i2', nv * 4, o + oxyz).reshape(-1, 4)
        P = X[:, :3] / 64.0
        n = X[:, 3].view(np.uint16)
        lat, lng = (n >> 8) * 2 * np.pi / 255, (n & 255) * 2 * np.pi / 255
        N = np.stack([np.cos(lng) * np.sin(lat), np.sin(lng) * np.sin(lat), np.cos(lat)], 1)
        c = np.cross(P[T[:, 1]] - P[T[:, 0]], P[T[:, 2]] - P[T[:, 0]])
        bad += int(((c * N[T[:, 0]]).sum(1) > 1e-9).sum())
        tris += nt
        o += send
    check(bad == 0, '%s: every triangle wound clockwise from outside (%d of %d wrong)' % (name, bad, tris))
    gone = back['surfaces'][rig.order.index('lid')]['frames'][2]
    check(max(abs(c) for p in gone for c in p) == 0.0, '%s: a hidden part is folded to a point in its frame' % name)

img = fr.render(rig.pose_tris({'lid': 90}), 30, 20, 128)
check(sum(1 for p in img.getdata() if p != fr.BG) > 500, 'the renderer draws the model')
print('PASS' if not fails else 'FAILED: %d' % len(fails))
sys.exit(1 if fails else 0)
