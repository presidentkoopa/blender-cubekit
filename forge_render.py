# A Blender-free picture of any CubeKit model, MD3 or list of triangles: orthographic, z-buffered, unlit (the
# model's own per-side shading, as in the game), so models can be built and checked on a machine with no Blender.
#
# Views: yaw turns round the up axis (0 = looking at the gun's RIGHT side, muzzle to the right of the picture),
# pitch tilts the camera down (+) or up (-). Axes as in every CubeKit gun: x = rear -> muzzle, y = left, z = up.
#
#   import forge_render as fr
#   img = fr.render(fr.model_tris(model), yaw=30, pitch=20, size=512)
#   fr.sheet([(img, 'three quarter'), ...], cols=3).save('sheet.png')
import math

import numpy as np
from PIL import Image, ImageDraw

BG = (38, 40, 48)
OUTLINE = (12, 12, 14)


def model_tris(model, xform=None, part_xforms=None, only=None):
    """Triangles of a forge.Model's outside faces: [(p0, p1, p2, rgb, part)].

    xform: a function p -> p applied to every corner (whole model). part_xforms: {part: fn} for posed parts.
    only: a set of part names to draw (None = all)."""
    out = []
    for part, pts, d, rgb in model.faces():
        if only is not None and part not in only:
            continue
        f = (part_xforms or {}).get(part)
        if f:
            pts = [f(p) for p in pts]
        if xform:
            pts = [xform(p) for p in pts]
        out.append((pts[0], pts[1], pts[2], rgb, part))
        out.append((pts[0], pts[2], pts[3], rgb, part))
    return out


def md3_tris(md3, frame=0, texture=None, scale=1.0, flip_y=False):
    """Triangles of a read MD3 (md3io.read_md3), coloured from the texture at each triangle's centre uv,
    shaded by the triangle's facing the way CubeKit shades cube sides."""
    tex = None
    if texture is not None:
        tex = np.asarray(texture.convert('RGB'))
    out = []
    for s in md3['surfaces']:
        vs = s['frames'][min(frame, len(s['frames']) - 1)]
        for a, b, c in s['tris']:
            p = [tuple(v * scale for v in vs[i]) for i in (a, b, c)]
            if flip_y:
                p = [(x, -y, z) for x, y, z in p]
            col = (170, 170, 170)
            if tex is not None:
                u = sum(s['uv'][i][0] for i in (a, b, c)) / 3.0
                v = sum(s['uv'][i][1] for i in (a, b, c)) / 3.0
                h, w = tex.shape[:2]
                col = tuple(int(x) for x in tex[int(v % 1.0 * h) % h, int(u % 1.0 * w) % w])
            n = np.cross(np.subtract(p[1], p[0]), np.subtract(p[2], p[0]))
            ln = np.linalg.norm(n) or 1.0
            n = n / ln
            k = 0.62 + 0.5 * max(0.0, n[2]) - 0.12 * max(0.0, -n[2]) + 0.1 * abs(n[1]) - 0.05 * abs(n[0])
            col = tuple(int(max(0, min(255, c * k))) for c in col)
            out.append((p[0], p[1], p[2], col, s['name']))
    return out


def _rot(yaw, pitch):
    cy, sy = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
    cp, sp = math.cos(math.radians(pitch)), math.sin(math.radians(pitch))
    # world -> camera: yaw about z, then pitch about the camera's x. Camera looks along +y (depth), screen x, z up.
    rz = np.array([[cy, sy, 0], [-sy, cy, 0], [0, 0, 1]])
    rx = np.array([[1, 0, 0], [0, cp, -sp], [0, sp, cp]])
    return rx @ rz


def render(tris, yaw=0.0, pitch=0.0, size=512, bounds=None, pad=0.06, bg=BG, outline=True, aspect=1.0,
           return_bounds=False, return_ids=False):
    """tris: [(p0, p1, p2, rgb, part)]. bounds: (sx0, sx1, sz0, sz1) screen box in model units, to frame several
    pictures alike (pass the same bounds for every pose). Returns a PIL image (and the bounds when asked; with
    return_ids also a function point -> the part seen at that point's pixel, and whether the point is in front)."""
    W, H = int(size), int(size * aspect)
    img = np.zeros((H, W, 3), np.uint8)
    img[:] = bg
    zb = np.full((H, W), np.inf)
    idb = np.full((H, W), -1, np.int32)
    if not tris:
        im = Image.fromarray(img)
        return (im, bounds) if return_bounds else im
    R = _rot(yaw, pitch)
    P = np.array([[t[0], t[1], t[2]] for t in tris], float)          # (n, 3, 3)
    C = P @ R.T                                                       # camera space: x right, y depth, z up
    if bounds is None:
        sx0, sx1 = C[:, :, 0].min(), C[:, :, 0].max()
        sz0, sz1 = C[:, :, 2].min(), C[:, :, 2].max()
        cx, cz = (sx0 + sx1) / 2, (sz0 + sz1) / 2
        half = max((sx1 - sx0) / 2, (sz1 - sz0) / 2 / aspect) * (1 + pad * 2)
        bounds = (cx - half, cx + half, cz - half * aspect, cz + half * aspect)
    sx0, sx1, sz0, sz1 = bounds
    kx = W / (sx1 - sx0)
    kz = H / (sz1 - sz0)
    X = (C[:, :, 0] - sx0) * kx
    Y = (sz1 - C[:, :, 2]) * kz
    D = C[:, :, 1]
    for i in range(len(tris)):
        x, y, d = X[i], Y[i], D[i]
        x0, x1 = max(int(math.floor(x.min())), 0), min(int(math.ceil(x.max())), W - 1)
        y0, y1 = max(int(math.floor(y.min())), 0), min(int(math.ceil(y.max())), H - 1)
        if x0 > x1 or y0 > y1:
            continue
        den = (y[1] - y[2]) * (x[0] - x[2]) + (x[2] - x[1]) * (y[0] - y[2])
        if abs(den) < 1e-9:
            continue
        gx, gy = np.meshgrid(np.arange(x0, x1 + 1) + 0.5, np.arange(y0, y1 + 1) + 0.5)
        a = ((y[1] - y[2]) * (gx - x[2]) + (x[2] - x[1]) * (gy - y[2])) / den
        b = ((y[2] - y[0]) * (gx - x[2]) + (x[0] - x[2]) * (gy - y[2])) / den
        c = 1 - a - b
        m = (a >= -1e-4) & (b >= -1e-4) & (c >= -1e-4)
        if not m.any():
            continue
        z = a * d[0] + b * d[1] + c * d[2]
        sub = zb[y0:y1 + 1, x0:x1 + 1]
        m &= z < sub
        if not m.any():
            continue
        sub[m] = z[m]
        img[y0:y1 + 1, x0:x1 + 1][m] = tris[i][3]
        idb[y0:y1 + 1, x0:x1 + 1][m] = i
    if outline:
        # a dark line where depth jumps (silhouettes and part edges), so shapes read like the game's pixel outlines
        filled = np.isfinite(zb)
        zz = np.where(filled, zb, 1e9)
        edge = np.zeros_like(filled)
        thr = 0.6 * max(1.0, (sx1 - sx0) / W * 4)
        for dy, dx in ((0, 1), (1, 0)):
            a = zz[:H - dy, :W - dx]
            b = zz[dy:, dx:]
            e = np.abs(a - b) > thr
            edge[:H - dy, :W - dx] |= e & (a > b) & filled[:H - dy, :W - dx] | e & ~filled[dy:, dx:] & filled[:H - dy, :W - dx]
            edge[dy:, dx:] |= e & (b > a) & filled[dy:, dx:] | e & ~filled[:H - dy, :W - dx] & filled[dy:, dx:]
        img[edge] = (img[edge] * 0.35).astype(np.uint8)
    im = Image.fromarray(img)
    if return_ids:
        def seen(p, tol=0.6):
            c = R @ np.asarray(p, float)
            x, y = int((c[0] - sx0) * kx), int((sz1 - c[2]) * kz)
            if not (0 <= x < W and 0 <= y < H):
                return None, False
            i = idb[y, x]
            return (tris[i][4] if i >= 0 else None), bool(c[1] <= zb[y, x] + tol)
        return (im, bounds, seen) if return_bounds else (im, seen)
    return (im, bounds) if return_bounds else im


def frame_bounds(tri_sets, yaw, pitch, pad=0.06, aspect=1.0):
    """One screen box that holds every set of triangles (several poses drawn at the same size and place)."""
    R = _rot(yaw, pitch)
    pts = np.array([p for ts in tri_sets for t in ts for p in t[:3]], float) @ R.T
    sx0, sx1 = pts[:, 0].min(), pts[:, 0].max()
    sz0, sz1 = pts[:, 2].min(), pts[:, 2].max()
    cx, cz = (sx0 + sx1) / 2, (sz0 + sz1) / 2
    half = max((sx1 - sx0) / 2, (sz1 - sz0) / 2 / aspect) * (1 + pad * 2)
    return (cx - half, cx + half, cz - half * aspect, cz + half * aspect)


def label(img, text, col=(235, 235, 235)):
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, img.width, 14], fill=(20, 20, 24))
    d.text((4, 1), text, fill=col)
    return img


def sheet(items, cols=3, title=None):
    """items: [(PIL image, caption)] -> one picture, captions on top of each cell."""
    w = max(i.width for i, _ in items)
    h = max(i.height for i, _ in items)
    rows = (len(items) + cols - 1) // cols
    top = 18 if title else 0
    out = Image.new('RGB', (w * cols, h * rows + top), (20, 20, 24))
    if title:
        ImageDraw.Draw(out).text((6, 3), title, fill=(255, 220, 120))
    for n, (im, cap) in enumerate(items):
        im = label(im.copy(), cap)
        out.paste(im, ((n % cols) * w, top + (n // cols) * h))
    return out
