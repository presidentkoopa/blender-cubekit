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


def _surface(rig, part, poses, uvmap, xform, skin, name=None):
    """One MD3 surface from one part, or from a list of parts (a group: they still move one by one, frame by frame;
    a surface is only a group of vertices that share a skin slot)."""
    parts = [part] if isinstance(part, str) else list(part)
    faces = [(p, f) for p in parts for f in rig.parts[p]]
    tris, uvs = [], []
    # the engine's front side is CLOCKWISE seen from outside (the cross product points in), as kvx2md3 writes it;
    # worked out per face after xform, so a mirroring xform (det < 0) still comes out right
    X = np.eye(4) if xform is None else xform
    for k, (p, (pts, d, rgb)) in enumerate(faces):
        b = 4 * k
        q = [X[:3, :3] @ np.asarray(v, float) for v in pts[:3]]
        n = X[:3, :3] @ np.asarray(d, float)
        if np.dot(np.cross(q[1] - q[0], q[2] - q[0]), n) > 0:
            tris += [(b, b + 2, b + 1), (b, b + 3, b + 2)]
        else:
            tris += [(b, b + 1, b + 2), (b, b + 2, b + 3)]
        uvs += [uvmap[rgb]] * 4
    frames, normals = [], []
    for pose in poses:
        V, N = [], []
        for p in parts:
            m = rig.world(pose, p)
            if xform is not None:
                m = xform @ m
            r = m[:3, :3]
            P = np.array([v for pts, d, rgb in rig.parts[p] for v in pts], float).reshape(-1, 3)
            D = np.repeat(np.array([d for pts, d, rgb in rig.parts[p]], float).reshape(-1, 3), 4, axis=0)
            if p in pose.get('_hide', ()):          # a part not in this pose: folded to one point (draws nothing)
                V.append(np.zeros_like(P))
            else:
                V.append(P @ r.T + m[:3, 3])
            N.append(D @ r.T)
        frames.append(np.concatenate(V) if V else np.zeros((0, 3)))
        normals.append(np.concatenate(N) if N else np.zeros((0, 3)))
    return {'name': name or parts[0], 'shader': skin, 'tris': tris, 'uv': uvs, 'frames': frames, 'normals': normals}


MAX_SURFACES = 32        # QuestZDoom 17.3 / GZDoom: SurfaceSkin takes surfaces 0-31 ("Invalid MD3 Surface 32")


def surface_groups(rig, groups=None, only=None):
    """[(surface name, [parts])]: one surface per part, except the parts named in groups {surface: [parts]}."""
    groups = groups or {}
    grouped = {p: g for g, ps in groups.items() for p in ps}
    out, seen = [], set()
    for p in rig.order:
        if only is not None and p not in only:
            continue
        g = grouped.get(p)
        if g is None:
            out.append((p, [p]))
        elif g not in seen:
            seen.add(g)
            out.append((g, [q for q in groups[g] if q in rig.parts and (only is None or q in only)]))
    return out


def export(rig, poses, out_dir, name, xform=None, per_part=True, only=None, groups=None):
    """poses: [(pose name, pose dict)]. Writes <name>.md3, <name>.png, parts/<name>_<part>.md3. -> file list.
    only: a list of parts to write (a sub-assembly: the belt and its tab, the box with the belt in it).
    groups: {surface name: [parts]} written as one surface each (they still move separately in every frame): keeps
    a model under the engine's 32 addressable surfaces (MAX_SURFACES)."""
    os.makedirs(out_dir, exist_ok=True)
    img, uvmap = palette(rig)
    skin = name + '.png'
    img.save(os.path.join(out_dir, skin))
    pdicts = [p for _, p in poses]
    fnames = [n[:15] for n, _ in poses]
    sg = surface_groups(rig, groups, only)
    if len(sg) > MAX_SURFACES:
        print('forge_md3: %s has %d surfaces; only %d can be given skins in MODELDEF (pass groups=)' % (
            name, len(sg), MAX_SURFACES))
    surfs = [_surface(rig, ps, pdicts, uvmap, xform, skin, g) for g, ps in sg]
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


def modeldef(rig, cls, path, name, place, layers, clear='rsr_clear.png', only=None, groups=None):
    """MODELDEF text for one MD3 with a surface per part (export()), drawn as several layers: each layer shows only
    its own parts by giving every other surface a fully transparent skin (SurfaceSkin <model> <surface> clear), the
    way BD22 VR Reloaded's hand reload already splits Machinegun_rsr.md3 into gun and box (MODELDEF.rsr).
    place: the MODELDEF lines that place the gun (Scale, Offset, angles), as a list of strings.
    layers: [(sprite, [parts shown], [(frame letter, md3 frame), ...]), ...]."""
    order = surface_groups(rig, groups, only)
    if len(order) > MAX_SURFACES:
        raise ValueError('%d surfaces: SurfaceSkin reaches only %d (group parts: groups=)' % (len(order), MAX_SURFACES))
    out = ['// written by CubeKit forge_md3.modeldef: %s, %d surfaces' % (name, len(order))]
    for sprite, parts, frames in layers:
        out.append('Model %s\t// layer %s: %s' % (cls, sprite, ', '.join(parts)))
        out.append('{')
        out.append('\tPath "%s"' % path)
        out.append('\tModel 0 "%s.md3"' % name)
        for i, (g, ps) in enumerate(order):
            shown = any(p in parts for p in ps)
            out.append('\tSurfaceSkin 0 %d "%s"\t// %s' % (i, (name + '.png') if shown else clear, g))
        out += ['\t' + line for line in place]
        for letter, f in frames:
            out.append('\tFrameIndex %s %s 0 %d' % (sprite, letter, f))
        out.append('}')
    return '\n'.join(out) + '\n'


def zscript_geo(rig, cls, xform=None, ramps=None, source=''):
    """ZScript constants for the game's hand reload, written from the rig so model and code never disagree: every
    moving part's pivot, axis and range, and every grab point, in the exported MD3's own units and frame (after
    `xform`). ramps: {part: (frames, first value, step)} for the ramp files. The reload code turns these into the
    controller's space through the gun's MODELDEF placement (as BD22 VR Reloaded's rsr_m203_geo.zs numbers are)."""
    X = np.eye(4) if xform is None else xform

    def v3(p):
        q = X[:3, :3] @ np.asarray(p, float) + X[:3, 3]
        return '{%.3f, %.3f, %.3f}' % tuple(np.round(q, 3) + 0.0)

    flip = np.linalg.det(X[:3, :3]) < 0

    def d3(a, hinge=False):
        # a mirroring xform turns a turn's sense around: a hinge's axis flips with it, so the same angle still opens
        q = X[:3, :3] @ np.asarray(a, float)
        if hinge and flip:
            q = -q
        q = q / (np.linalg.norm(q) or 1.0) + 0.0          # + 0.0: no '-0.0000'
        return '{%.4f, %.4f, %.4f}' % tuple(np.round(q, 4) + 0.0)

    out = ['// written by CubeKit forge_md3.zscript_geo%s. Units and frame: the exported MD3\'s own.' %
           (' from ' + source if source else ''), 'class %s abstract play' % cls, '{']
    for p in rig.order:
        j = rig.joints[p]
        if j.kind not in ('hinge', 'slide'):
            continue
        n = p.upper()
        out.append('\t// %s: %s%s' % (p, j.kind, (' - ' + j.note) if j.note else ''))
        if j.kind == 'hinge':
            out.append('\tstatic const double %s_PIVOT[] = %s;' % (n, v3(j.pivot)))
        out.append('\tstatic const double %s_AXIS[] = %s;' % (n, d3(j.axis, j.kind == 'hinge')))
        out.append('\tconst %s_MIN = %.3f;\t// %s' % (n, j.limits[0], 'degrees' if j.kind == 'hinge' else 'units'))
        out.append('\tconst %s_MAX = %.3f;' % (n, j.limits[1]))
        if ramps and p in ramps:
            f, v0, st = ramps[p]
            out.append('\tconst %s_RAMP_FRAMES = %d;\t// ramp frame k = value %.3f + k * %.3f' % (n, f, v0, st))
    for g, (part, pt, turn, note) in sorted(getattr(rig, 'grabs', {}).items()):
        out.append('\tstatic const double GRAB_%s[] = %s;\t// on %s (at rest)' % (g.upper(), v3(pt), part))
    out.append('}')
    return '\n'.join(out) + '\n'
