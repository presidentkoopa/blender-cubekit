# Belts, chains and other strings of identical pieces that follow a path, for forge_rig. No Blender.
# Built for the HUD Machinegun's ammunition belt (examples/hud_machinegun): 16 round-and-link pieces that lie in
# the feed tray, climb out of the box, or hang from a fresh box, one path per pose.
#
#   mats = chain_mats(path, pitch=1.75, count=17, across=(1, 0, 0))   # a 4x4 per piece, head first
#   for i, m in enumerate(mats): rig.add_faces('belt_%02d' % i, piece_faces, m)   # rest = the first path
#   pose['belt_03'] = chain_pose(new_mats[3], rest_mats[3])                     # later paths, as rig values
#
# A piece's template is built with the string running along +y (piece i+1 sits +pitch in y from piece i) and its
# `across` axis (a round's length) along x. On the path the template's +y follows the path's direction and x stays
# on `across`.
import numpy as np

from forge_rig import frame_from


def resample(path, pitch, count, start=0.0):
    """Points and unit directions every `pitch` along a 3D polyline, the first at arc length `start` (beyond its end:
    the last point, so extra pieces pile up out of sight, e.g. inside a box). A negative start puts the first pieces
    before the path's head, along its first direction (a belt advanced into the gun)."""
    P = [np.asarray(p, float) for p in path]
    seg = [np.linalg.norm(P[i + 1] - P[i]) for i in range(len(P) - 1)]
    out = []
    for k in range(count):
        s = start + k * pitch
        if s < 0:
            t = (P[1] - P[0]) / (seg[0] or 1.0)
            out.append((P[0] + t * s, t))
            continue
        for i, L in enumerate(seg):
            if s <= L or i == len(seg) - 1:
                t = (P[i + 1] - P[i]) / (L or 1.0)
                out.append((P[i] + t * min(s, L), t))
                break
            s -= L
    return out


def chain_mats(path, pitch, count, across=(1.0, 0.0, 0.0), offset=(0.0, 0.0, 0.0), start=0.0):
    """A 4x4 per piece placing its template on the path (head first). offset is added to every path point (e.g. the
    x where the rounds start). start: arc length of the first piece (advance a belt by one link: start=-pitch...
    or +pitch to pull it back)."""
    off = np.asarray(offset, float)
    return [frame_from(p + off, across, t) for p, t in resample(path, pitch, count, start)]


def plane_path(points_yz, x=0.0):
    """A path drawn as (y, z) points in a side plane at a given x (how the belt was drawn for the Machinegun)."""
    return [(x, y, z) for y, z in points_yz]


def chain_pose(mat, rest):
    """The rig value (a 4x4) that moves a piece from its rest placement to `mat`."""
    return mat @ np.linalg.inv(rest)


def sag(a, b, n, depth):
    """n points from a to b hanging `depth` below the straight line (a parabola: belts and slings between two holds)."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    pts = []
    for i in range(n):
        t = i / (n - 1)
        p = a + (b - a) * t
        p[2] -= depth * 4 * t * (1 - t)
        pts.append(tuple(p))
    return pts


def even(path, n=64):
    """The path as n points evenly spaced along it."""
    P = [np.asarray(p, float) for p in path]
    L = sum(np.linalg.norm(P[i + 1] - P[i]) for i in range(len(P) - 1))
    return [p for p, _ in resample(path, L / (n - 1), n)]


def _length(path):
    P = [np.asarray(p, float) for p in path]
    return sum(np.linalg.norm(P[i + 1] - P[i]) for i in range(len(P) - 1))


def blend_paths(a, b, t, n=64, align='head', step=0.5):
    """A path part way from path a to path b, point by point: a belt that moves between two lies follows a
    belt-shaped curve all the way, instead of each piece cutting its own corner.
    align='head': both resampled evenly (n points). align='tail': matched by distance from their ENDS every `step`
    (paths that share their tail, a belt folded in a box, keep that part still while the head moves)."""
    if align == 'head':
        A, B = even(a, n), even(b, n)
        return [tuple(pa + (pb - pa) * t) for pa, pb in zip(A, B)]
    ra, rb = list(reversed(a)), list(reversed(b))
    L = max(_length(ra), _length(rb))
    k = int(L / step) + 1
    A = [p for p, _ in resample(ra, step, k)]
    B = [p for p, _ in resample(rb, step, k)]
    # beyond a path's head, carry on along its first direction (resample piles points up at the end otherwise)
    for P, src in ((A, ra), (B, rb)):
        Ls = _length(src)
        for i in range(len(P)):
            if i * step > Ls:
                e = np.asarray(src[-1], float)
                d = e - np.asarray(src[-2], float)
                d /= (np.linalg.norm(d) or 1.0)
                P[i] = e + d * (i * step - Ls)
    return list(reversed([tuple(pa + (pb - pa) * t) for pa, pb in zip(A, B)]))
