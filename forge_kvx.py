# A forge.Model -> a KVX voxel (the Build format GZDoom / QuestZDoom load through VOXELDEF or MODELDEF), no Blender.
# Asked for by the BD22 pickup work (rsq_brutaldoom_reloaded tools/voxpickups/CUBEKIT_NOTES.md, lesson 8) and needed to
# make a pickup and a HUD model from ONE design (the HUD Machinegun's world pickup: examples/hud_machinegun).
#
#   import forge_kvx
#   forge_kvx.write(model, 'gun.kvx', unit=0.25, pivot='bottom')      # one quarter cube = one voxel
#   forge_kvx.write(model, 'gun_pickup.kvx', unit=1.0)                 # one whole cube = one voxel (a cell's colour:
#                                                                      # the one most of its quarter cells have)
# Axes: KVX x = the model's x, KVX y = the model's -y... no: KVX y = the model's y, KVX z counts DOWN from the top.
# The palette keeps up to 255 colours (index 255 is left for the game); more raises, so pick flat colours.
# Slabs are cut so that each slab's side-face bits are exact for every voxel in it (the faces GZDoom's
# FVoxelModel::MakeSlabPolys draws), the top bit only on its first voxel and the bottom bit only on its last.
import math
import struct
from collections import Counter

import forge


def voxels(model, unit=0.25):
    """{(i, j, k) grid index (z up): (r, g, b)} for a model sampled at `unit` main cubes per voxel."""
    F = forge.FINE
    q = {}
    for cell, v in model.full.items():
        for i in range(F):
            for j in range(F):
                for k in range(F):
                    q[(cell[0] * F + i, cell[1] * F + j, cell[2] * F + k)] = v[0]
    for cell, sub in model.fine.items():
        for (i, j, k), v in sub.items():
            q[(cell[0] * F + i, cell[1] * F + j, cell[2] * F + k)] = v[0]
    n = int(round(unit * F))
    if n <= 1:
        return {p: tuple(int(round(c)) for c in col) for p, col in q.items()}
    groups = {}
    for (x, y, z), col in q.items():
        groups.setdefault((x // n, y // n, z // n), []).append(tuple(int(round(c)) for c in col))
    out = {}
    for p, cols in groups.items():
        if len(cols) * 2 >= n ** 3:             # half or more of the cell filled: a voxel (CubeKit's merge rule)
            out[p] = Counter(cols).most_common(1)[0][0]
    return out


def squash(vox, depth):
    """Make a voxel model at most `depth` voxels thick in y (side to side), keeping what shows from each side: the
    BD voxel pack's weapon pickups are flat (the Machinegun's is ~4 thick), so a CubeKit design meant as a pickup
    can be pressed to the pack's look (CUBEKIT_NOTES lesson 5, 'max_depth')."""
    ys = [p[1] for p in vox]
    y0, y1 = min(ys), max(ys)
    if y1 - y0 + 1 <= depth:
        return dict(vox)
    mid = (y0 + y1) / 2.0
    k = (depth - 1) / float(y1 - y0)
    out, far = {}, {}
    for (x, y, z), c in vox.items():
        ny = int(round((y - mid) * k + (depth - 1) / 2.0))
        key = (x, ny, z)
        d = abs(y - mid)                       # the voxel furthest out wins: it is the one seen from that side
        if key not in out or d > far[key]:
            out[key], far[key] = c, d
    return out


def write(model, path, unit=0.25, pivot='bottom', depth=None):
    """pivot: 'bottom' (bottom centre, things that stand on the floor), 'centre', or (x, y, z) in voxels from the
    low corner with z up. depth: press to at most this many voxels side to side (squash). -> (size, number of
    voxels, number of colours)."""
    vox = voxels(model, unit)
    if depth:
        vox = squash(vox, depth)
    xs = [p[0] for p in vox]
    ys = [p[1] for p in vox]
    zs = [p[2] for p in vox]
    x0, y0, z0 = min(xs), min(ys), min(zs)
    X, Y, Z = max(xs) - x0 + 1, max(ys) - y0 + 1, max(zs) - z0 + 1
    if max(X, Y, Z) > 256:
        raise ValueError('KVX is at most 256 voxels a side: %dx%dx%d (use a bigger unit)' % (X, Y, Z))
    cols = sorted(set(vox.values()))
    if len(cols) > 255:
        raise ValueError('%d colours; KVX keeps 255' % len(cols))
    idx = {c: i for i, c in enumerate(cols)}
    # KVX space: z down from the top
    grid = {(x - x0, y - y0, (Z - 1) - (z - z0)): idx[c] for (x, y, z), c in vox.items()}

    def solid(x, y, z):
        return (x, y, z) in grid
    sides = ((1, (-1, 0, 0)), (2, (1, 0, 0)), (4, (0, -1, 0)), (8, (0, 1, 0)))
    xoff, xyoff, data = [], [], bytearray()
    for x in range(X):
        xoff.append(len(data))
        row = []
        for y in range(Y):
            row.append(len(data) - xoff[-1])
            zl = sorted(z for z in range(Z) if solid(x, y, z))
            # keep only voxels that show at least one face
            show = [z for z in zl if any(not solid(x + d[0], y + d[1], z + d[2]) for _, d in sides)
                    or not solid(x, y, z - 1) or not solid(x, y, z + 1)]
            i = 0
            while i < len(show):
                z = show[i]
                bits = sum(b for b, d in sides if not solid(x + d[0], y + d[1], z + d[2]))
                j = i
                while (j + 1 < len(show) and show[j + 1] == show[j] + 1 and j + 1 - i < 255 and
                       sum(b for b, d in sides if not solid(x + d[0], y + d[1], show[j + 1] + d[2])) == bits):
                    j += 1
                run = show[i:j + 1]
                cull = bits | (16 if not solid(x, y, run[0] - 1) else 0) | (32 if not solid(x, y, run[-1] + 1) else 0)
                data += bytes([run[0], len(run), cull]) + bytes(grid[(x, y, zz)] for zz in run)
                i = j + 1
        row.append(len(data) - xoff[-1])
        xyoff.append(row)
    xoff.append(len(data))
    hdr = (X + 1) * 4 + X * (Y + 1) * 2
    if pivot == 'bottom':
        piv = (X / 2.0, Y / 2.0, float(Z))
    elif pivot == 'centre':
        piv = (X / 2.0, Y / 2.0, Z / 2.0)
    else:
        piv = (pivot[0], pivot[1], Z - pivot[2])
    body = struct.pack('<6i', X, Y, Z, *(int(round(p * 256)) for p in piv))
    body += struct.pack('<%di' % (X + 1), *(o + hdr for o in xoff))
    for row in xyoff:
        body += struct.pack('<%dH' % (Y + 1), *row)
    body += bytes(data)
    pal = bytearray()
    for i in range(256):
        c = cols[i] if i < len(cols) else (0, 0, 0)
        pal += bytes(min(63, int(round(v / 255.0 * 63))) for v in c)
    with open(path, 'wb') as fh:
        fh.write(struct.pack('<i', len(body)) + body + bytes(pal))
    return (X, Y, Z), len(vox), len(cols)
