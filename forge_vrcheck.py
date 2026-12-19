# VR checks for an articulated HUD model, no Blender: is every part a hand grabs big enough, where is it from the
# main hand, how far does it travel, which way. Writes a Markdown table for the design's notes.
#
#   import forge_vrcheck as vc
#   print(vc.report(rig, grabs={'feed_cover': 'off hand, latch at the back'}, grip='pistol_grip',
#                   travels={'feed_cover': ('idle', 'cover_open')}, poses=dict(poses)))
#
# Units are the model's. For a HUD gun built one unit = one centimetre (a 100-unit gun ~ a real 1 m machine gun),
# the numbers read as cm. A hand in VR finds a part by distance (the RSR scripts use 9 to 13 cm); a grab target's
# MIDDLE side (a tab is thin but can still be pinched) should not be much under 2 cm or a hand will slide past it.
# A part worked by a controller button (the trigger) is marked '(button)' in its description and not size-checked.
import numpy as np

MIN_GRAB = 2.0


def part_box(rig, part, pose=None):
    pts = [p for _, pts, _, _ in rig.posed_faces(pose or {}, only={part}) for p in pts]
    if not pts:
        return None
    a = np.array(pts)
    return a.min(0), a.max(0)


def centre(rig, part, pose=None):
    b = part_box(rig, part, pose)
    return None if b is None else (b[0] + b[1]) / 2


def report(rig, grabs, grip, travels=None, poses=None):
    rows = ['| Part | Grabbed by | Size (x, y, z) | Middle side | From the grip | Travel | Check |',
            '| --- | --- | --- | --- | --- | --- | --- |']
    g = centre(rig, grip)
    for part, who in grabs.items():
        b = part_box(rig, part)
        if b is None:
            rows.append('| %s | %s | (no faces) | | | | MISSING |' % (part, who))
            continue
        size = b[1] - b[0]
        c = (b[0] + b[1]) / 2
        tr = ''
        if travels and part in travels and poses:
            a, z = travels[part]
            ca, cz = centre(rig, part, poses[a]), centre(rig, part, poses[z])
            d = cz - ca
            tr = '%.1f toward (%+.2f, %+.2f, %+.2f)' % (np.linalg.norm(d), *(d / (np.linalg.norm(d) or 1)))
        mid = sorted(size)[1]
        ok = 'button' if '(button)' in who else ('ok' if mid >= MIN_GRAB else 'SMALL: under %.0f' % MIN_GRAB)
        rows.append('| %s | %s | %.1f x %.1f x %.1f | %.1f | %.1f | %s | %s |' % (
            part, who, size[0], size[1], size[2], mid, np.linalg.norm(c - g), tr, ok))
    return '\n'.join(rows)


def sight_check(rig, pose, grab, view=(-35.0, 25.0), size=480):
    """Can the player SEE a grab point from the usual place (behind, right, above)? Renders the pose and looks at the
    pixel under the grab point: -> (part drawn there, True if the grab point is the front-most thing there)."""
    import forge_render as fr
    tris = rig.pose_tris(pose)
    _, seen = fr.render(tris, view[0], view[1], size, return_ids=True)
    return seen(rig.grab_point(grab, pose))
