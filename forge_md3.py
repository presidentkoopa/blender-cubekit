# An articulated CubeKit model (forge_rig.Rig) -> MD3 files for GZDoom / QuestZDoom, with no Blender:
#   - one MD3 with ONE SURFACE PER PART and ONE FRAME PER POSE (the whole reload in one file), and
#   - one MD3 per part (same frames, same space), for separate model slots or PSprite layers,
#   - one small palette texture: every flat colour is a TEXELS x TEXELS square and each face samples its middle,
#     so the game's texture smoothing never mixes two colours (the look stays flat).
# xform (a 4x4) moves the model into the game's frame (e.g. the old model's tilt, so old MODELDEF offsets fit).
import math
import os

import numpy as np
from PIL import Image

import md3io

TEXELS = 4


def palette(rig):
    cols = sorted({rgb for faces in rig.parts.values() for _, _, rgb in faces})
    n = int(math.ceil(math.sqrt(len(cols))))
    size = 1
    while size < n * TEXELS:
        size *= 2
    per_row = size // TEXELS
    img = Image.new('RGB', (size, size), (255, 0, 255))
    px = img.load()
    uv = {}
    for i, c in enumerate(cols):
        cx, cy = (i % per_row) * TEXELS, (i // per_row) * TEXELS
        for a in range(TEXELS):
            for b in range(TEXELS):
                px[cx + a, cy + b] = c
        uv[c] = ((cx + TEXELS / 2) / size, (cy + TEXELS / 2) / size)
    return img, uv


def _surface(rig, part, poses, uvmap, xform, skin):
    faces = rig.parts[part]
    tris, uvs = [], []
    # the engine's front side is CLOCKWISE seen from outside (the cross product points in), as kvx2md3 writes it;
    # worked out per face after xform, so a mirroring xform (det < 0) still comes out right
    X = np.eye(4) if xform is None else xform
    for k, (pts, d, rgb) in enumerate(faces):
        b = 4 * k
        q = [X[:3, :3] @ np.asarray(p, float) for p in pts[:3]]
        n = X[:3, :3] @ np.asarray(d, float)
        if np.dot(np.cross(q[1] - q[0], q[2] - q[0]), n) > 0:
            tris += [(b, b + 2, b + 1), (b, b + 3, b + 2)]
        else:
            tris += [(b, b + 1, b + 2), (b, b + 2, b + 3)]
        uvs += [uvmap[rgb]] * 4
    P = np.array([p for pts, d, rgb in faces for p in pts], float).reshape(-1, 3)
    D = np.repeat(np.array([d for pts, d, rgb in faces], float).reshape(-1, 3), 4, axis=0)
    frames, normals = [], []
    for pose in poses:
        m = rig.world(pose, part)
        if xform is not None:
            m = xform @ m
        r = m[:3, :3]
        if part in pose.get('_hide', ()):          # a part not in this pose: folded to one point (draws nothing)
            vs = np.zeros_like(P)
        else:
            vs = P @ r.T + m[:3, 3]
        frames.append(vs)
        normals.append(D @ r.T)
    return {'name': part, 'shader': skin, 'tris': tris, 'uv': uvs, 'frames': frames, 'normals': normals}


def export(rig, poses, out_dir, name, xform=None, per_part=True, only=None):
    """poses: [(pose name, pose dict)]. Writes <name>.md3, <name>.png, parts/<name>_<part>.md3. -> file list.
    only: a list of parts to write (a sub-assembly: the belt and its tab, the box with the belt in it)."""
    os.makedirs(out_dir, exist_ok=True)
    img, uvmap = palette(rig)
    skin = name + '.png'
    img.save(os.path.join(out_dir, skin))
    pdicts = [p for _, p in poses]
    fnames = [n[:15] for n, _ in poses]
    surfs = [_surface(rig, part, pdicts, uvmap, xform, skin) for part in rig.order if only is None or part in only]
    files = [os.path.join(out_dir, skin)]
    path = os.path.join(out_dir, name + '.md3')
    md3io.write_md3(path, name, surfs, fnames)
    files.append(path)
    if per_part:
        pd = os.path.join(out_dir, 'parts')
        os.makedirs(pd, exist_ok=True)
        for s in surfs:
            p = os.path.join(pd, '%s_%s.md3' % (name, s['name']))
            md3io.write_md3(p, s['name'], [s], fnames)
            files.append(p)
    return files


def export_ramp(rig, part, values, out_dir, name, xform=None, base_pose=None, with_children=()):
    """One MD3 for ONE hand-driven part, a frame per step along its range (values: degrees or units).

    In the game a part a hand moves is best its own PSprite layer: the script turns the hand's distance along the
    part's track into a fraction and shows frame round(fraction * (len(values) - 1)). with_children: parts that ride
    on this one (a sight on a cover) written as more surfaces of the same file."""
    os.makedirs(out_dir, exist_ok=True)
    img, uvmap = palette(rig)
    poses = []
    for v in values:
        p = dict(base_pose or {})
        p[part] = v
        poses.append(p)
    skin = name + '.png'
    surfs = [_surface(rig, pp, poses, uvmap, xform, skin) for pp in (part,) + tuple(with_children)]
    path = os.path.join(out_dir, '%s_%s_ramp.md3' % (name, part))
    md3io.write_md3(path, part, surfs, [('f%d' % i) if isinstance(v, np.ndarray) else ('%g' % v)[:15]
                                        for i, v in enumerate(values)])
    return path
