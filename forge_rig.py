# Articulated CubeKit models without Blender: every part has a pivot, an axis and a range; a pose is a set of
# values; parts follow their parent. Built for first-person (HUD) weapon models whose reload is done by hand in
# VR: covers that open, boxes that come off, belts that lift out, launcher tubes that slide. See docs/HUD_MODELS.md.
#
#   rig = Rig.from_model(model)                     # one rigid piece per forge part name
#   rig.hinge('feed_cover', pivot=(44, 0, 5), axis=(0, 1, 0), limits=(-85, 0))
#   rig.slide('charging_handle', axis=(-1, 0, 0), limits=(0, 12))
#   rig.add_instance('belt_00', template_model, parent=None)   # a part made from a small model of its own
#   rig.pose_tris({'feed_cover': -80, 'charging_handle': 12})  # -> triangles for forge_render
#
# Units are the model's (main cubes). Angles in degrees, right-hand rule about the axis (with axis (0, 1, 0) a
# positive angle tips +x down toward -z... check with a render: lessons in docs/HUD_MODELS.md).
import math

import numpy as np


def mat_translate(v):
    m = np.eye(4)
    m[:3, 3] = v
    return m


def mat_rotate(axis, deg, pivot=(0, 0, 0)):
    a = np.asarray(axis, float)
    a = a / (np.linalg.norm(a) or 1.0)
    t = math.radians(deg)
    c, s = math.cos(t), math.sin(t)
    x, y, z = a
    r = np.array([[c + x * x * (1 - c), x * y * (1 - c) - z * s, x * z * (1 - c) + y * s],
                  [y * x * (1 - c) + z * s, c + y * y * (1 - c), y * z * (1 - c) - x * s],
                  [z * x * (1 - c) - y * s, z * y * (1 - c) + x * s, c + z * z * (1 - c)]])
    m = np.eye(4)
    m[:3, :3] = r
    p = np.asarray(pivot, float)
    m[:3, 3] = p - r @ p
    return m


def frame_from(origin, x_axis, y_axis):
    """A 4x4 whose columns are the given axes (z = x cross y), placed at origin."""
    x = np.asarray(x_axis, float)
    x /= np.linalg.norm(x)
    y = np.asarray(y_axis, float)
    y = y - x * (y @ x)
    y /= np.linalg.norm(y)
    z = np.cross(x, y)
    m = np.eye(4)
    m[:3, 0], m[:3, 1], m[:3, 2], m[:3, 3] = x, y, z, origin
    return m


def apply(m, p):
    return tuple((m[:3, :3] @ np.asarray(p, float) + m[:3, 3]).tolist())


class Joint:
    def __init__(self, part, kind='fixed', pivot=(0, 0, 0), axis=(0, 1, 0), limits=(0.0, 0.0), parent=None,
                 note=''):
        self.part, self.kind, self.pivot, self.axis = part, kind, tuple(pivot), tuple(axis)
        self.limits, self.parent, self.note = tuple(limits), parent, note

    def local(self, value, strict=True):
        """The joint's own move for a pose value: a number (degrees for a hinge, units for a slide) or a 4x4."""
        if value is None:
            return np.eye(4)
        if isinstance(value, np.ndarray):
            return value
        lo, hi = self.limits
        if strict and self.kind in ('hinge', 'slide') and not (min(lo, hi) - 1e-6 <= value <= max(lo, hi) + 1e-6):
            raise ValueError('%s: %s %.2f outside its range %r' % (self.part, self.kind, value, self.limits))
        if self.kind == 'hinge':
            return mat_rotate(self.axis, value, self.pivot)
        if self.kind == 'slide':
            a = np.asarray(self.axis, float)
            return mat_translate(a / (np.linalg.norm(a) or 1) * value)
        return np.eye(4)


class Rig:
    def __init__(self, name='rig'):
        self.name = name
        self.parts = {}          # part -> [(corners[4], normal, rgb)] at rest, in model units
        self.joints = {}         # part -> Joint
        self.order = []

    @classmethod
    def from_model(cls, model, name=None, merge=True):
        """merge=True: same-colour neighbouring sides become one quad (forge_mesh; wants forge.NOISE = 0)."""
        r = cls(name or model.name)
        if merge:
            import forge_mesh
            faces = forge_mesh.merged_faces(model)
        else:
            faces = model.faces()
        for part, pts, d, rgb in faces:
            if part not in r.parts:
                r.parts[part] = []
                r.order.append(part)
                r.joints[part] = Joint(part)
            r.parts[part].append((pts, d, tuple(int(round(c)) for c in rgb)))
        return r

    def add_faces(self, part, faces, rest=None):
        """A part from another model's faces (a belt link, a round), moved to `rest` (4x4) for its rest place."""
        rest = np.eye(4) if rest is None else rest
        out = []
        for pts, d, rgb in faces:
            out.append(([apply(rest, p) for p in pts], tuple(np.round(rest[:3, :3] @ np.asarray(d, float), 6)),
                        tuple(int(round(c)) for c in rgb)))
        self.parts[part] = out
        if part not in self.order:
            self.order.append(part)
        self.joints.setdefault(part, Joint(part))

    def hinge(self, part, pivot, axis, limits, parent=None, note=''):
        self.joints[part] = Joint(part, 'hinge', pivot, axis, limits, parent, note)

    def slide(self, part, axis, limits, parent=None, note='', pivot=(0, 0, 0)):
        self.joints[part] = Joint(part, 'slide', pivot, axis, limits, parent, note)

    def free(self, part, parent=None, note='', pivot=(0, 0, 0)):
        """A part placed by a full 4x4 per pose (a detachable box, a belt link, a loose round)."""
        self.joints[part] = Joint(part, 'free', pivot, (0, 0, 0), (0, 0), parent, note)

    def fixed(self, part, parent=None, note=''):
        self.joints[part] = Joint(part, 'fixed', (0, 0, 0), (0, 0, 0), (0, 0), parent, note)

    def world(self, pose, part, _seen=None):
        w = pose.get('_world')
        if w is not None and part in w:          # a whole-model placement given directly (exploded views)
            return w[part]
        j = self.joints[part]
        m = j.local(pose.get(part))
        if j.parent:
            m = self.world(pose, j.parent) @ m
        return m

    def posed_faces(self, pose, only=None, hide=()):
        """[(part, corners, normal, rgb)] for a pose. hide: parts not drawn in this pose (a round not yet in hand)."""
        out = []
        for part in self.order:
            if (only is not None and part not in only) or part in hide or part in pose.get('_hide', ()):
                continue
            m = self.world(pose, part)
            r = m[:3, :3]
            for pts, d, rgb in self.parts[part]:
                out.append((part, [apply(m, p) for p in pts], tuple((r @ np.asarray(d, float)).tolist()), rgb))
        return out

    def pose_tris(self, pose, only=None, hide=()):
        tris = []
        for part, pts, d, rgb in self.posed_faces(pose, only, hide):
            tris.append((pts[0], pts[1], pts[2], rgb, part))
            tris.append((pts[0], pts[2], pts[3], rgb, part))
        return tris

    # ---------------------------------------------------------------- grab points (where a hand works a part)
    def grab(self, name, part, point, yaw=0.0, pitch=0.0, roll=0.0, note=''):
        """A named place a hand takes hold of: on `part`, at `point` in that part's REST frame, the hand turned
        (yaw about z, pitch about y, roll about x; roll 0 = palm down, 90 = palm toward +y, -90 toward -y, 180 up).
        It rides the part in every pose."""
        if not hasattr(self, 'grabs'):
            self.grabs = {}
        self.grabs[name] = (part, tuple(point), (yaw, pitch, roll), note)

    def grab_mat(self, name, pose):
        """The 4x4 that puts a hand (palm centre at its origin) on grab point `name` in a pose."""
        part, p, (yaw, pitch, roll), _ = self.grabs[name]
        m = mat_translate(p) @ mat_rotate((0, 0, 1), yaw) @ mat_rotate((0, 1, 0), pitch) @ mat_rotate((1, 0, 0), roll)
        return self.world(pose, part) @ m

    def grab_point(self, name, pose):
        return self.grab_mat(name, pose)[:3, 3]

    def table(self):
        """Markdown table of every part's joint: what moves, round what, how far."""
        rows = ['| Part | Moves | Pivot (x, y, z) | Axis | Range | Parent | Note |', '| --- | --- | --- | --- | --- | --- | --- |']
        for p in self.order:
            j = self.joints[p]
            rng = '' if j.kind in ('fixed', 'free') else '%g to %g %s' % (j.limits[0], j.limits[1],
                                                                         'deg' if j.kind == 'hinge' else 'units')
            piv = '' if j.kind in ('fixed', 'slide') else '(%g, %g, %g)' % j.pivot
            ax = '' if j.kind in ('fixed', 'free') else '(%g, %g, %g)' % j.axis
            rows.append('| %s | %s | %s | %s | %s | %s | %s |' % (p, j.kind, piv, ax, rng, j.parent or '', j.note))
        return '\n'.join(rows)


# ---------------------------------------------------------------- in-betweens
def _quat(r):
    t = np.trace(r)
    if t > 0:
        s = math.sqrt(t + 1.0) * 2
        q = np.array([0.25 * s, (r[2, 1] - r[1, 2]) / s, (r[0, 2] - r[2, 0]) / s, (r[1, 0] - r[0, 1]) / s])
    else:
        i = int(np.argmax([r[0, 0], r[1, 1], r[2, 2]]))
        j, k = (i + 1) % 3, (i + 2) % 3
        s = math.sqrt(1.0 + r[i, i] - r[j, j] - r[k, k]) * 2
        q = np.zeros(4)
        q[0] = (r[k, j] - r[j, k]) / s
        q[1 + i] = 0.25 * s
        q[1 + j] = (r[j, i] + r[i, j]) / s
        q[1 + k] = (r[k, i] + r[i, k]) / s
    return q / np.linalg.norm(q)


def _mat(q):
    w, x, y, z = q
    return np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)],
                     [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)],
                     [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]])


def blend_mats(a, b, t, pivot=(0.0, 0.0, 0.0)):
    """Between two rigid moves: the rotation turned part way (slerp) and the pivot's path a straight line, so a
    part swings instead of cutting the corner and shrinking (what the engine's straight vertex blend does)."""
    qa, qb = _quat(a[:3, :3]), _quat(b[:3, :3])
    if np.dot(qa, qb) < 0:
        qb = -qb
    d = float(np.clip(np.dot(qa, qb), -1, 1))
    if d > 0.9995:
        q = qa + (qb - qa) * t
    else:
        th = math.acos(d)
        q = (math.sin((1 - t) * th) * qa + math.sin(t * th) * qb) / math.sin(th)
    q /= np.linalg.norm(q)
    p = np.asarray(pivot, float)
    pa, pb = a[:3, :3] @ p + a[:3, 3], b[:3, :3] @ p + b[:3, 3]
    r = _mat(q)
    m = np.eye(4)
    m[:3, :3] = r
    m[:3, 3] = (pa + (pb - pa) * t) - r @ p
    return m


def tween(rig, a, b, t):
    """A pose part way (t = 0..1) from pose a to pose b: hinges and slides by their own value, free parts by
    blend_mats about their pivot. Parts hidden in either pose stay hidden for the first / second half."""
    out = {}
    for part in rig.order:
        va, vb = a.get(part), b.get(part)
        if va is None and vb is None:
            continue
        j = rig.joints[part]
        if isinstance(va, np.ndarray) or isinstance(vb, np.ndarray) or j.kind == 'free':
            ma = va if isinstance(va, np.ndarray) else np.eye(4)
            mb = vb if isinstance(vb, np.ndarray) else np.eye(4)
            out[part] = blend_mats(ma, mb, t, j.pivot)
        else:
            out[part] = (va or 0.0) + ((vb or 0.0) - (va or 0.0)) * t
    out['_hide'] = list(a.get('_hide', ())) if t < 0.5 else list(b.get('_hide', ()))
    return out


# ---------------------------------------------------------------- collisions between parts, per pose
def collisions(rig, pose, solids, step=0.5, ignore=(), depth=0.2, where=False):
    """Parts that pass through each other in a pose. solids: {part: inside(x, y, z) -> bool} in the part's REST
    frame (for a forge part: lambda p: model.at(*p) is not None and model.at(*p)[2] == name). Each part's faces are
    sampled every `step` and pushed `depth` inward; a sample inside another part's solid is a hit.
    -> {(part_a, part_b): hits}, or with where=True {(a, b): [sample points in b's rest frame]} (to find the spot).
    ignore: pairs (a, b) expected to touch or nest."""
    hits = {}
    ign = {tuple(sorted(p)) for p in ignore}
    inv = {p: np.linalg.inv(rig.world(pose, p)) for p in solids}
    hidden = set(pose.get('_hide', ()))
    for part, pts, d, rgb in rig.posed_faces(pose):
        if part in hidden:
            continue
        p0, p1, p3 = (np.asarray(pts[i], float) for i in (0, 1, 3))
        nu = max(1, int(np.linalg.norm(p1 - p0) / step))
        nw = max(1, int(np.linalg.norm(p3 - p0) / step))
        n = np.asarray(d, float)
        for i in range(nu):
            for k in range(nw):
                q = p0 + (p1 - p0) * (i + 0.5) / nu + (p3 - p0) * (k + 0.5) / nw - n * depth
                for other, inside in solids.items():
                    if other == part or other in hidden or tuple(sorted((part, other))) in ign:
                        continue
                    m = inv[other]
                    r = m[:3, :3] @ q + m[:3, 3]
                    if inside(*r):
                        key = tuple(sorted((part, other)))
                        if where:
                            hits.setdefault((part, other), []).append(tuple(np.round(r, 2)))
                        else:
                            hits[key] = hits.get(key, 0) + 1
    return hits


class Occupancy:
    """A part's cells as a boolean grid of quarter cubes, for fast collision tests (many points at once).
    Occupancy(model, part, rest=None): the cells of forge part `part` of `model`; rest: the 4x4 that placed this
    model in the rig (an instanced template, e.g. a belt piece), so points are taken back through its inverse."""
    def __init__(self, model, part, rest=None):
        import forge
        F = forge.FINE
        cells = []
        for cell, v in model.full.items():
            if v[2] == part:
                cells += [(cell[0] * F + i, cell[1] * F + j, cell[2] * F + k)
                          for i in range(F) for j in range(F) for k in range(F)]
        for cell, sub in model.fine.items():
            for (i, j, k), v in sub.items():
                if v[2] == part:
                    cells.append((cell[0] * F + i, cell[1] * F + j, cell[2] * F + k))
        self.F = F
        self.inv = None if rest is None else np.linalg.inv(rest)
        if not cells:
            self.lo = np.zeros(3, int)
            self.grid = np.zeros((1, 1, 1), bool)
            return
        c = np.array(cells)
        self.lo = c.min(0)
        hi = c.max(0)
        self.grid = np.zeros(hi - self.lo + 1, bool)
        self.grid[tuple((c - self.lo).T)] = True

    def contains(self, pts):
        """pts (n, 3) in the part's rest frame -> (n,) bool."""
        p = np.asarray(pts, float)
        if self.inv is not None:
            p = p @ self.inv[:3, :3].T + self.inv[:3, 3]
        q = np.floor(p * self.F).astype(int) - self.lo
        ok = np.all((q >= 0) & (q < np.array(self.grid.shape)), axis=1)
        out = np.zeros(len(p), bool)
        out[ok] = self.grid[tuple(q[ok].T)]
        return out

    def __call__(self, x, y, z):
        return bool(self.contains([[x, y, z]])[0])


def collisions_fast(rig, pose, solids, step=0.5, ignore=(), depth=0.2):
    """collisions() for Occupancy solids, vectorised: the same answer in a fraction of the time."""
    ign = {tuple(sorted(p)) for p in ignore}
    hidden = set(pose.get('_hide', ()))
    inv = {p: np.linalg.inv(rig.world(pose, p)) for p in solids}
    samples = {}
    for part, pts, d, rgb in rig.posed_faces(pose):
        if part in hidden:
            continue
        p0, p1, p3 = (np.asarray(pts[i], float) for i in (0, 1, 3))
        nu = max(1, int(np.linalg.norm(p1 - p0) / step))
        nw = max(1, int(np.linalg.norm(p3 - p0) / step))
        a = (np.arange(nu) + 0.5) / nu
        b = (np.arange(nw) + 0.5) / nw
        A, B = np.meshgrid(a, b, indexing='ij')
        q = p0 + (p1 - p0) * A.reshape(-1, 1) + (p3 - p0) * B.reshape(-1, 1) - np.asarray(d, float) * depth
        samples.setdefault(part, []).append(q)
    hits = {}
    for part, qs in samples.items():
        Q = np.concatenate(qs)
        for other, occ in solids.items():
            if other == part or other in hidden or tuple(sorted((part, other))) in ign:
                continue
            m = inv[other]
            n = int(occ.contains(Q @ m[:3, :3].T + m[:3, 3]).sum())
            if n:
                key = tuple(sorted((part, other)))
                hits[key] = hits.get(key, 0) + n
    return hits


def exploded(rig, pose=None, spread=0.6, lift=None, only=None):
    """A pose with every part pulled away from the whole's centre (an exploded view: shows that every part is its
    own piece). spread: how far, as a share of each part's distance from the centre; lift: {part: (dx, dy, dz)}
    extra moves. Parts keep their pose's turn. The result places parts directly ('_world'), not through joints."""
    pose = dict(pose or {})
    cents = {}
    for p in rig.order:
        if only is not None and p not in only:
            continue
        pts = np.array([v for pts, d, c in rig.parts[p] for v in pts])
        cents[p] = (pts.min(0) + pts.max(0)) / 2
    mid = np.mean(list(cents.values()), axis=0)
    world = {}
    for p, c in cents.items():
        w = rig.world(pose, p)
        d = (w[:3, :3] @ c + w[:3, 3] - mid) * spread + np.asarray((lift or {}).get(p, (0, 0, 0)), float)
        world[p] = mat_translate(d) @ w
    return {'_hide': list(pose.get('_hide', ())), '_world': world}
