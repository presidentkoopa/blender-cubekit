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
