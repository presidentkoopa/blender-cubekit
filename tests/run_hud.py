"""run_hud.py - the HUD-model route works with no Blender (2026-12-19). Plain Python + numpy + PIL:

    python tests/run_hud.py

Builds a small hinged model (a box with a lid), checks that merging faces keeps the same surface area, that a hinge
turns the right way and refuses values out of range, that a hidden part draws nothing, that the MD3 written reads back
with one surface per part and one frame per pose, every triangle wound as the engine wants (clockwise seen from
outside: the cross product of its edges points against its normal), also through a mirroring xform, that a KVX
writes and reads back, that a chain keeps its spacing, that in-betweens turn half way, and that the renderer draws
something. Exit 0 = pass."""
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

# KVX: header, size and palette read back
import struct as _st
import forge_kvx  # noqa: E402
d = tempfile.mkdtemp()
size, nvox, ncol = forge_kvx.write(m, os.path.join(d, 'crate.kvx'), unit=0.25)
data = open(os.path.join(d, 'crate.kvx'), 'rb').read()
nb, X, Y, Z = _st.unpack_from('<4i', data, 0)
check((X, Y, Z) == size and nb == len(data) - 4 - 768, 'kvx: size %r and byte count match' % (size,))
check(ncol <= 255 and data[-768:][:3] != b'' , 'kvx: palette written (%d colours)' % ncol)
size1, _, _ = forge_kvx.write(m, os.path.join(d, 'crate1.kvx'), unit=1.0)
sizef, _, _ = forge_kvx.write(m, os.path.join(d, 'cratef.kvx'), unit=0.25, depth=5)
check(sizef[1] == 5 and sizef[0] == size[0], 'kvx: depth=5 presses it to 5 voxels side to side (%r)' % (sizef,))
check(size1[0] * 4 == size[0], 'kvx: a whole cube per voxel is a quarter as long (%d vs %d)' % (size1[0], size[0]))

# chain and tween
import forge_chain  # noqa: E402
from forge_rig import tween, blend_mats, mat_rotate  # noqa: E402
mats = forge_chain.chain_mats([(0, 0, 0), (0, 10, 0), (0, 10, -10)], 2.0, 8)
gaps = [np.linalg.norm(mats[i + 1][:3, 3] - mats[i][:3, 3]) for i in range(7)]
check(all(abs(g - 2.0) < 1e-6 or i == 4 for i, g in enumerate(gaps)), 'chain: pieces 2 apart along the path')
mid = tween(rig, {}, {'lid': 90}, 0.5)
check(abs(mid['lid'] - 45) < 1e-9, 'tween: a hinge half way is half the angle')
a, b = np.eye(4), mat_rotate((0, 0, 1), 90, (5, 0, 0))
h = blend_mats(a, b, 0.5, (5, 0, 0))
check(np.allclose(h[:3, :3], mat_rotate((0, 0, 1), 45)[:3, :3]), 'blend_mats: half way is half the turn (slerp)')

# collisions: the lid turned down into the body hits it, and the fast check agrees with the slow one
from forge_rig import Occupancy, collisions, collisions_fast, exploded  # noqa: E402
rig2 = Rig.from_model(m)
rig2.fixed('body')
rig2.hinge('lid', (8, 0, 5.5), (0, 1, 0), (-90, 100), 'body')
S = {'body': Occupancy(m, 'body'), 'lid': Occupancy(m, 'lid')}
bad = {'lid': -60}
f, s_ = collisions_fast(rig2, bad, S), collisions(rig2, bad, S)
check(bool(f) and f == s_, 'collisions: a lid turned into the body is found, fast == slow (%r)' % (f,))
check(not collisions_fast(rig2, {'lid': 90}, S), 'collisions: the lid opened clear is clean')
# grab points ride their part
rig2.grab('lid_edge', 'lid', (0.5, 0, 6.5))
g0, g1 = rig2.grab_point('lid_edge', {}), rig2.grab_point('lid_edge', {'lid': 90})
check(g1[2] > g0[2] + 5, 'grab: a grab point on the lid rises with it (%.1f -> %.1f)' % (g0[2], g1[2]))
# exploded view: every part moved, none lost
ex = exploded(rig2, {}, spread=0.5)
check(set(ex['_world']) == set(rig2.order), 'exploded: every part placed')

# ZScript numbers from the rig reproduce the written frames, also through a mirroring xform
import re  # noqa: E402
X = np.diag([1.0, -1.0, 1.0, 1.0]) @ mat_rotate((0, 1, 0), 30)
d = tempfile.mkdtemp()
forge_md3.export(rig, [('shut', {}), ('open', {'lid': 70})], d, 'crate', xform=X, per_part=False)
z = forge_md3.zscript_geo(rig, 'Crate', X)
back = md3io.read_md3(open(os.path.join(d, 'crate.md3'), 'rb').read())
lid = [x for x in back['surfaces'] if x['name'] == 'lid'][0]
piv = [float(v) for v in re.search(r'LID_PIVOT\[\] = \{([^}]*)\}', z).group(1).split(',')]
ax = [float(v) for v in re.search(r'LID_AXIS\[\] = \{([^}]*)\}', z).group(1).split(',')]
R = mat_rotate(ax, 70, piv)
err = np.abs(np.array(lid['frames'][0]) @ R[:3, :3].T + R[:3, 3] - np.array(lid['frames'][1])).max()
check(err < 0.05, 'zscript_geo: pivot and axis turn frame 0 into the open frame (error %.3f), mirrored too' % err)

img = fr.render(rig.pose_tris({'lid': 90}), 30, 20, 128)
check(int((np.asarray(img) != np.array(fr.BG)).any(2).sum()) > 500, 'the renderer draws the model')
print('PASS' if not fails else 'FAILED: %d' % len(fails))
sys.exit(1 if fails else 0)
