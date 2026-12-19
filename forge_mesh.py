# Fewer faces for game export, no Blender: forge.Model.faces() gives one quad per whole cube side (each cube has
# its own wobble colour) and merged quads only among quarter cubes. With flat colours (forge.NOISE = 0, the
# look of the series' voxels) neighbouring whole-cube sides of one colour can merge too: this does it, at the
# whole-cube level and at the quarter level, so a HUD gun goes from ~80 000 quads to ~10 000.
from collections import defaultdict


def _greedy(cells):
    out = []
    for a, b in sorted(cells):
        if (a, b) not in cells:
            continue
        wa = 1
        while (a + wa, b) in cells:
            wa += 1
        hb = 1
        while all((a + t, b + hb) in cells for t in range(wa)):
            hb += 1
        for t in range(wa):
            for s in range(hb):
                cells.discard((a + t, b + s))
        out.append((a, b, wa, hb))
    return out


def merged_faces(model):
    """[(part, corners[4], direction, rgb)] like Model.faces(), with same-colour coplanar neighbours merged."""
    groups = defaultdict(set)
    for part, pts, d, rgb in model.faces():
        ax = 0 if d[0] else (1 if d[1] else 2)
        u, w = [n for n in range(3) if n != ax]
        xs = [p[u] for p in pts]
        ws = [p[w] for p in pts]
        size = max(xs) - min(xs)
        sizew = max(ws) - min(ws)
        rgb = tuple(int(round(c)) for c in rgb)
        plane = pts[0][ax]
        if abs(size - round(size)) < 1e-6 and abs(sizew - round(sizew)) < 1e-6 and \
                abs(min(xs) - round(min(xs))) < 1e-6 and abs(min(ws) - round(min(ws))) < 1e-6:
            unit = 1.0
        else:
            unit = 0.25
        key = (d, round(plane * 4), part, rgb, unit)
        for i in range(int(round(size / unit))):
            for j in range(int(round(sizew / unit))):
                groups[key].add((int(round(min(xs) / unit)) + i, int(round(min(ws) / unit)) + j))
    out = []
    for (d, plane4, part, rgb, unit), cells in groups.items():
        ax = 0 if d[0] else (1 if d[1] else 2)
        u, w = [n for n in range(3) if n != ax]
        for a, b, wa, hb in _greedy(cells):
            pts = []
            for ea, eb in ((0, 0), (1, 0), (1, 1), (0, 1)):
                p = [0.0, 0.0, 0.0]
                p[ax] = plane4 / 4.0
                p[u] = (a + ea * wa) * unit
                p[w] = (b + eb * hb) * unit
                pts.append(tuple(p))
            out.append((part, pts, d, rgb))
    return out
