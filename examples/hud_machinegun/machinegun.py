# BD22's Machinegun as a first-person (HUD) CubeKit model: belt-fed from a 100-round box, an under-barrel 40 mm
# launcher, every part a reload or a hand touches its own piece with its own pivot (see machinegun_rig()).
# Example only: CubeKit's README keeps game models out of the framework; this one shows the HUD-model route.
#
# Units: ONE MAIN CUBE = ONE GAME UNIT (the old Machinegun.md3 is about 100 units long; this is too), half and
# quarter cubes for detail a VR player sees close. Axes as every CubeKit gun: x = butt -> muzzle, y = the gun's
# LEFT, z = up; the bore on y = 0, z = 0.
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..'))

import numpy as np                                  # noqa: E402
import forge                                        # noqa: E402
forge.NOISE = 0.0          # flat colours, as the series' voxels (and so same-colour sides merge into one quad)
import forge_parts as fp                            # noqa: E402
from forge import hash01, mul                       # noqa: E402
from forge_rig import Rig, mat_rotate, mat_translate, frame_from   # noqa: E402
import forge_chain as fc                            # noqa: E402

# ---------------------------------------------------------------- colours (flat, a handful, as the series' voxels)
# Measured from the old Machinegun.png by area (iteration 21): body 24-32, grip 64, steel with a blue cast (48, 48, 56),
# camo (80-88, 72, 56) / (72, 96, 64) / (128, 128, 96). Ours are those, the darks lifted ~10 to read in a headset.
BLACK = (42, 42, 46)          # receiver, stock: the old model's near-black, lifted so its shapes read in a headset
STEEL = (62, 64, 72)          # cover, barrel parts
DARK = (26, 26, 28)           # bores, slots, rubber
GREY = (74, 74, 74)           # pistol grip (the old model's grey grip)
BRIGHT = (128, 130, 134)      # worn steel: feed tray, bolt face, muzzle
BRASS = (204, 160, 70)
COPPER = (176, 96, 52)
GREENTIP = (78, 140, 66)      # 5.56 mm green tip: one accent that says "rounds" at arm's length
LINK = (74, 74, 78)
OLIVE = (72, 96, 64)          # the ammo box: pixel camo in four flat colours, as the old pouch's camo
TAN = (128, 128, 96)
BROWN = (86, 72, 56)
DKGREEN = (50, 64, 46)
WEBBING = (60, 64, 42)
GL = (42, 43, 46)             # the launcher
GL_RND = (176, 160, 104)      # 40 mm case
GL_HEAD = (96, 104, 62)
YELLOW = (210, 180, 60)
TAB = (190, 186, 170)         # the belt's starter tab: the thing a hand grabs, the brightest thing on the belt

# ---------------------------------------------------------------- sizes (game units)
RCV_X = (19.0, 57.0)          # receiver
RCV_W = 2.75                  # half width
RCV_Z = (-5.0, 4.0)
TRAY_X = (37.0, 47.5)         # feed tray under the cover
TRAY_Z = 2.0                  # tray floor (rounds lie on it)
COVER_X = (24.0, 48.0)
COVER_Z = (4.0, 5.5)
COVER_HINGE = (48.0, 0.0, 4.5)
ROUND_X0 = 39.5               # a round's base, in the tray (rounds point at the muzzle)
ROUND_LEN = 7.0
ROUND_R = 0.75
LINK_PITCH = 1.75
BELT_LINKS = 16
BOX = (38.5, 47.5, -1.5, 5.5, -15.5, -5.0)   # x0 x1 y0 y1 z0 z1 (sits under the receiver, toward the left side)
BOX_MOUTH = (43.0, 5.5 - 1.75, -5.0)           # where the belt leaves the box (top, left)
GL_TUBE = (62.0, 92.0)
GL_ZC = -9.75
GL_R = 3.25
GL_BORE = 2.25
GL_TRAVEL = 11.0
CH_X = (46.0, 49.5)           # charging handle, right side (-y)
CH_TRAVEL = 12.0


def _camo(x, y, z):
    """Pixel camo: blotches on a whole-cube grid, four flat colours."""
    a = math.floor(x / 1.0)
    b = math.floor(y / 1.0)
    c = math.floor(z / 1.0)
    n = (math.sin(a * 0.9 + c * 0.4) + math.sin(c * 0.8 - b * 0.7 + a * 0.3) + hash01(a // 2, b // 2, c // 2, 5))
    if n > 1.4:
        return TAN
    if n > 0.6:
        return OLIVE
    if n > -0.3:
        return DKGREEN
    return BROWN


def build():
    m = forge.Model('machinegun')

    # ---- receiver: a long box, the tray recess on top under the cover, the ejection port on the right
    m.part = 'receiver'
    m.box(RCV_X[0], RCV_X[1], -RCV_W, RCV_W, RCV_Z[0], RCV_Z[1], BLACK, edge=0.5, bevel=0.5)
    m.box(TRAY_X[0] - 1, COVER_X[1], -RCV_W + 0.5, RCV_W - 0.5, TRAY_Z, RCV_Z[1] + 1, None, size=0.25, carve=True)
    m.box(COVER_X[0], COVER_X[1], -RCV_W - 1, RCV_W + 1, RCV_Z[1] - 0.01, RCV_Z[1] + 1, None, size=0.25, carve=True)
    # feed opening on the left (the belt comes in) and the link chute on the right (empty links go out)
    m.box(ROUND_X0 - 0.5, ROUND_X0 + ROUND_LEN + 0.5, RCV_W - 1, RCV_W + 1, TRAY_Z - 0.25, RCV_Z[1] + 0.5, None,
          size=0.25, carve=True)
    m.box(ROUND_X0, ROUND_X0 + ROUND_LEN, -RCV_W - 1, -RCV_W + 1, TRAY_Z, TRAY_Z + 2.0, None, size=0.25, carve=True)
    # the bolt's channel: the receiver is hollow where the bolt runs back (found by the collision check)
    m.box(23.0, 46.5, -RCV_W + 0.25, -0.25, -3.25, -0.75, None, size=0.25, carve=True)
    m.box(38.0, 46.0, -RCV_W - 1, -RCV_W + 0.5, -3.0, -1.0, None, size=0.25, carve=True)   # ejection port
    m.groove([(31.0, -0.25), (50.0, -0.25)], '-y', depth=2, width=1)                     # charging slot (cut in)
    fp.screws_row(m, '+y', 22.0, 54.0, -3.5, 4, col=(66, 68, 72), kind='hex')
    fp.screws_row(m, '-y', 22.0, 54.0, -3.5, 4, col=(66, 68, 72), kind='hex')
    # lower receiver: a step out along the bottom, the trigger housing under it
    m.box(20.0, 56.5, -RCV_W - 0.25, RCV_W + 0.25, -5.0, -3.75, STEEL, size=0.25)
    m.box(27.0, 39.0, -1.75, 1.75, -6.0, -5.0, BLACK, size=0.5, edge=0.25)
    # a raised rib along each side at the bolt line
    for s_ in ('+y', '-y'):
        m.raised([(21.0, 1.25), (30.0, 1.25)], s_, STEEL, height=1)
        m.raised([(50.0, 1.25), (56.0, 1.25)], s_, STEEL, height=1)
    # panel lines: the side plate's outline cut in, rivets at its corners (reads as a stamped receiver up close)
    for s_ in ('+y', '-y'):
        m.groove([(21.0, -2.5), (53.0, -2.5)], s_, depth=1, width=1)
        m.groove([(21.0, -2.5), (21.0, 2.75)], s_, depth=1, width=1)
        m.groove([(53.0, -2.5), (53.0, 0.75)], s_, depth=1, width=1)
        for x_ in (22.0, 52.0):
            m.screw(x_, 2.0, s_, (74, 76, 80), kind='dot') if False else m.bolt(x_, 2.0, s_, (74, 76, 80))
    # front trunnion block and barrel nut
    m.box(54.0, 57.0, -RCV_W - 0.25, RCV_W + 0.25, -3.5, 3.0, STEEL, size=0.5, edge=0.25)
    # left belt guide: where the belt climbs up to the tray
    m.box(41.0, 47.0, RCV_W, RCV_W + 0.5, -4.0, TRAY_Z - 0.5, STEEL, size=0.25)
    # magwell-like box latch block under the receiver
    m.box(39.0, 51.0, -1.75, 2.0, -5.75, -5.0, STEEL, size=0.25)

    m.part = 'feed_tray'
    m.box(TRAY_X[0], TRAY_X[1], -RCV_W + 0.5, RCV_W - 0.5, TRAY_Z - 0.5, TRAY_Z, BRIGHT, size=0.25)   # inside the walls
    for y in (-2.0, 1.0):        # guide ribs the rounds lie between
        m.box(TRAY_X[0], TRAY_X[0] + 1.0, y, y + 1.0, TRAY_Z, TRAY_Z + 0.75, BRIGHT, size=0.25)

    # ---- feed cover: hinged at its front, the rail on top, the rear sight at the back
    m.part = 'feed_cover'
    m.box(COVER_X[0], COVER_X[1], -RCV_W - 0.25, RCV_W + 0.25, COVER_Z[0], COVER_Z[1], STEEL, size=0.5, edge=0.25)
    # under the cover: the feed pawl arm that pulls the belt across (worn steel, seen when the cover is up)
    m.box(ROUND_X0 + 5.0, ROUND_X0 + 6.75, -2.0, 2.0, COVER_Z[0] - 0.375, COVER_Z[0], BRIGHT, size=0.25)
    m.box(COVER_X[0] - 1.5, COVER_X[0], -1.5, 1.5, COVER_Z[0] - 0.5, COVER_Z[1] - 0.25, BRIGHT, size=0.25)  # latch
    for i in range(int((COVER_X[1] - COVER_X[0] - 6) / 1.0)):       # rail teeth
        x = COVER_X[0] + 3 + i * 1.0
        m.box(x, x + 0.5, -1.75, 1.75, COVER_Z[1], COVER_Z[1] + 0.75, BLACK, size=0.25)
    m.part = 'rear_sight'
    m.box(25.0, 28.0, -2.0, 2.0, COVER_Z[1], COVER_Z[1] + 2.5, BLACK, size=0.5, edge=0.25)
    m.box(25.0, 28.0, -0.5, 0.5, COVER_Z[1] + 1.25, COVER_Z[1] + 3, None, size=0.25, carve=True)

    # ---- stock and butt pad
    m.part = 'stock'
    # an M4-style stock as on the old model: a buffer tube from the receiver, a solid body with a sloped belly,
    # a tall butt plate
    m.cyl(9.0, 19.5, 0.0, 0.5, 1.75, BLACK, edge=0.25)                                   # buffer tube
    m.prism([(-1.0, -11.0), (1.5, -11.0), (11.0, -3.0), (13.5, -2.0), (13.5, 3.5), (-1.0, 4.5)],
            -2.25, 2.25, BLACK, edge=0.5, bevel=0.5)
    m.box(2.0, 5.0, -3.0, 3.0, -7.5, -6.5, None, size=0.25, carve=True)                         # sling slot
    m.groove([(1.0, 0.0), (12.0, 0.0)], '+y', depth=1, width=1)                                 # body seam
    m.groove([(1.0, 0.0), (12.0, 0.0)], '-y', depth=1, width=1)
    m.box(1.0, 12.5, -2.5, 2.5, 3.0, 3.75, STEEL, size=0.25)                                    # cheek rest edge
    m.box(-3.0, -1.0, -2.5, 2.5, -12.0, 5.0, DARK, size=0.5, edge=0.25, bevel=0.5)       # butt pad
    for z in range(-11, 4, 2):
        m.box(-3.25, -2.75, -2.0, 2.0, z, z + 0.5, (20, 20, 22), size=0.25)            # pad ribs
    m.box(16.0, 18.0, -2.25, 2.25, -1.0, 2.0, STEEL, size=0.25)                          # receiver end cap / sling loop
    m.box(16.5, 17.5, 2.25, 3.0, -0.5, 1.5, STEEL, size=0.25)

    # ---- pistol grip and trigger
    m.part = 'pistol_grip'
    m.prism([(25.0, -5.0), (31.5, -5.0), (27.5, -17.5), (26.0, -18.5), (21.0, -18.0), (21.5, -16.0)],
            -1.75, 1.75, GREY, edge=0.25, bevel=0.5)
    for i in range(3):                              # finger grooves down the front
        zf = -8.5 - i * 3.0
        xf = 30.5 - (-5.0 - zf) * (4.0 / 12.5) - 0.25
        m.box(xf - 0.75, xf + 1.0, -2.0, 2.0, zf - 0.75, zf + 0.25, None, size=0.25, carve=True)
    for s_ in ('+y', '-y'):                         # a stippled panel, sparse: grip texture without noise
        for i in range(4):
            for k in range(5):
                if (i + k) % 2 == 0:
                    m.decal(['#'], 23.0 + i * 1.25 - k * 0.3, -9.0 - k * 1.5, s_, (74, 74, 72), mode='carve')
    m.part = 'trigger_guard'
    m.box(30.0, 39.0, -0.75, 0.75, -10.0, -9.25, BLACK, size=0.25)           # a closed loop: bottom bar,
    m.box(38.25, 39.0, -0.75, 0.75, -9.5, -5.0, BLACK, size=0.25)            # front post,
    m.box(30.0, 31.0, -0.75, 0.75, -10.0, -8.0, BLACK, size=0.25)            # and the rear into the grip
    m.part = 'trigger'
    for i_ in range(14):                             # a trigger blade: steps forward as it goes down, then curls
        z_ = -5.0 - (i_ + 1) * 0.25
        x_ = 34.0 + (0.25 if i_ > 4 else 0.0) + (0.25 if i_ > 9 else 0.0)
        m.box(x_, x_ + 0.75, -0.375, 0.375, z_, z_ + 0.25, STEEL, size=0.25, part='trigger')

    # ---- charging handle (right side) and bolt (seen through the ejection port)
    m.part = 'charging_handle'
    # the receiver's half cubes reach y = -3.0 (edge snapping), so the handle starts there, not at -RCV_W
    m.box(CH_X[0], CH_X[1], -RCV_W - 2.5, -RCV_W - 0.25, -1.25, 1.0, STEEL, size=0.5, edge=0.25)
    m.box(CH_X[0] - 0.5, CH_X[1] + 0.5, -RCV_W - 2.75, -RCV_W - 2.0, -1.5, 1.25, BRIGHT, size=0.25)
    m.part = 'bolt'
    m.box(36.5, 46.0, -RCV_W + 0.25, -0.5, -3.0, -1.0, BRIGHT, size=0.25)

    # ---- handguard (fixed) and barrel group (barrel, heat shield, gas block, front sight, carry handle)
    m.part = 'handguard'
    # a quad rail: a box with rail teeth along the bottom and both sides, as the old model's handguard
    m.box(57.0, 84.0, -3.0, 3.0, -5.5, -1.0, BLACK, size=0.5, edge=0.25, bevel=0.5)
    for i in range(26):
        x = 57.5 + i * 1.0
        m.box(x, x + 0.5, -1.5, 1.5, -6.25, -5.5, BLACK, size=0.25)                      # bottom rail
        if 60 <= x <= 80:
            for y0, y1 in ((3.0, 3.75), (-3.75, -3.0)):
                m.box(x, x + 0.5, y0, y1, -4.25, -2.25, BLACK, size=0.25)                  # side rails
    m.box(59.5, 80.5, 3.0, 3.25, -4.5, -2.0, STEEL, size=0.25)                            # rail bases
    m.box(59.5, 80.5, -3.25, -3.0, -4.5, -2.0, STEEL, size=0.25)
    # sling ring on the left side, near the front
    for t in range(16):
        a_ = t / 16 * 2 * math.pi
        m.put(81.0 + 1.25 * math.cos(a_) - 0.125, 3.75, -3.25 + 1.25 * math.sin(a_) - 0.125, BRIGHT, 0.25)
    m.part = 'barrel'
    m.cyl(55.0, 92.0, 0.0, 0.0, 1.0, STEEL, edge=0.25)
    m.cyl(91.0, 97.0, 0.0, 0.0, 1.25, BLACK, edge=0.25)
    m.cyl(94.0, 98.0, 0.0, 0.0, 0.6, None, edge=0.25, carve=True)
    for i in range(3):
        x = 92.5 + i * 1.5
        m.box(x, x + 0.75, -1.5, 1.5, -0.25, 0.25, None, size=0.25, carve=True)       # flash hider slots
    # heat shield: a rounded cover over the barrel, as the old model's (a half tube, open below)
    m.cyl(62.0, 82.0, 0.0, 0.75, 3.0, STEEL, edge=0.25)
    m.box(61.5, 82.5, -3.5, 3.5, -2.5, 0.5, None, size=0.25, carve=True)
    m.cyl(61.0, 83.0, 0.0, 0.0, 1.0, STEEL, edge=0.25)                                    # the barrel under it
    for i in range(6):
        x = 64.0 + i * 3.0
        m.box(x, x + 1.0, -1.5, 1.5, 3.25, 4.0, None, size=0.25, carve=True)            # vent slots on top
    # exposed barrel, gas block and the gas regulator under it (the old model's front end)
    m.cyl(83.0, 92.0, 0.0, 0.0, 1.0, (84, 86, 92), edge=0.25)
    m.box(84.0, 87.0, -1.5, 1.5, -1.25, 1.25, BLACK, size=0.5, edge=0.25)               # gas block
    m.cyl(83.5, 89.0, 0.0, -2.5, 1.1, BLACK, edge=0.25)                                   # gas cylinder
    m.cyl(89.0, 90.0, 0.0, -2.5, 0.75, BRIGHT, edge=0.25)                                 # regulator knob
    m.cyl(57.0, 84.0, 0.0, -2.25, 0.6, STEEL, edge=0.25)                                  # gas tube
    m.part = 'front_sight'
    m.box(85.0, 86.5, -1.25, 1.25, 1.5, 4.5, BLACK, size=0.5, edge=0.25)
    m.box(85.5, 86.0, -0.25, 0.25, 4.5, 7.0, BLACK, size=0.25)
    m.box(85.0, 86.5, -1.75, -1.0, 4.0, 7.0, BLACK, size=0.25)
    m.box(85.0, 86.5, 1.0, 1.75, 4.0, 7.0, BLACK, size=0.25)
    m.part = 'carry_handle'
    m.box(57.5, 59.5, -1.0, 1.0, 3.75, 8.5, BLACK, size=0.5, edge=0.25)                 # stem
    m.prism([(60.0, 8.0), (60.25, 9.75), (50.75, 11.6), (50.5, 9.9)], -1.0, 1.0, BLACK, size=0.5, edge=0.25)
    m.prism([(56.0, 9.4), (56.25, 10.7), (51.0, 11.7), (50.75, 10.4)], -1.25, 1.25, DARK, size=0.25)   # grip wrap

    # ---- ammo box: pixel camo, a lid seam, a carry strap, the feed mouth on top left
    m.part = 'ammo_box'
    x0, x1, y0, y1, z0, z1 = BOX
    m.box(x0, x1, y0, y1, z0, z1, _camo, edge=0.5, bevel=0.5)
    m.box(x0 + 0.5, x1 - 0.5, y0 - 0.25, y1 + 0.25, z1 - 2.25, z1 - 1.75, WEBBING, size=0.25)      # lid seam
    m.box(x0 + 3.5, x0 + 5.5, y0 - 0.5, y0, z0 + 1.0, z1 - 1.0, WEBBING, size=0.25)              # strap right
    m.box(x0 + 3.5, x0 + 5.5, y1, y1 + 0.5, z0 + 1.0, z1 - 1.0, WEBBING, size=0.25)              # strap left
    m.box(BOX_MOUTH[0] - 4.0, BOX_MOUTH[0] + 4.5, y1 - 3.0, y1 - 1.0, z1 - 0.5, z1 + 0.25, DARK, size=0.25)
    m.box(x1 - 1.5, x1 + 0.25, -0.5, 1.5, z1 - 3.5, z1 - 1.0, BRIGHT, size=0.25)                 # latch tab
    STENCIL = ['###...#...###.###',
               '#....##...#...#..',
               '###...#...###.###',
               '..#...#.....#.#.#',
               '###..###.#..#.###']          # 5.56, a pixel stencil (quarter cubes)
    STENCIL = ['###.....###.###',
               '#.......#...#..',
               '###.....###.###',
               '..#.......#.#.#',
               '###..#..###.###']
    m.decal(STENCIL, x0 + 1.25, z1 - 3.0, '+y', (200, 190, 150), dot=1)
    m.decal(STENCIL, x0 + 1.25, z1 - 3.0, '-y', (200, 190, 150), dot=1)

    # ---- launcher: mount and trigger frame (fixed), tube (slides forward to open)
    m.part = 'gl_mount'
    m.box(58.0, 74.0, -2.0, 2.0, -6.0, -5.25, GL, size=0.25)
    m.box(58.0, 64.0, -GL_R, GL_R, GL_ZC - GL_R, -5.25, GL, size=0.5, edge=0.25, bevel=0.75)      # breech block
    m.box(57.0, 58.0, -0.75, 0.75, GL_ZC - 1.0, -5.5, GL, size=0.25)
    m.part = 'gl_sight_base'
    m.box(62.0, 66.0, 3.0, 4.0, -1.75, -0.5, GL, size=0.25)                      # on the left side rail
    m.part = 'gl_sight'
    # the launcher's leaf sight: folded flat along the gun, flips up about its rear edge (x) to aim a lob
    m.box(62.0, 66.0, 4.0, 4.5, -1.5, -0.75, STEEL, size=0.25)
    m.box(62.5, 65.5, 4.0, 4.5, -0.75, 1.5, STEEL, size=0.25)
    m.box(63.5, 64.5, 4.0, 4.5, 0.0, 1.0, None, size=0.25, carve=True)          # the peep
    m.box(62.5, 65.5, 4.0, 4.5, 1.5, 2.0, YELLOW, size=0.25)                     # range mark
    m.part = 'gl_guard'
    # the launcher's trigger guard: a closed loop from the breech block back to a post under the receiver
    m.box(49.5, 58.0, -0.75, 0.75, -14.0, -13.25, GL, size=0.25)                 # bottom bar
    m.box(49.5, 50.5, -0.75, 0.75, -14.0, -5.75, GL, size=0.25)                  # rear post up to the receiver
    m.box(56.0, 58.5, -1.0, 1.0, -13.5, -8.0, GL, size=0.5)                      # front post into the breech block
    m.box(50.5, 53.0, -0.5, 0.5, -6.75, -5.75, GL, size=0.25)                    # latch lever
    m.part = 'gl_trigger'
    for i_ in range(10):                             # a trigger blade: steps forward as it goes down, then curls
        z_ = -9.5 - (i_ + 1) * 0.25
        x_ = 54.0 + (0.25 if i_ > 3 else 0.0) + (0.25 if i_ > 6 else 0.0)
        m.box(x_, x_ + 0.75, -0.375, 0.375, z_, z_ + 0.25, STEEL, size=0.25, part='gl_trigger')
    m.part = 'gl_tube'
    m.cyl(GL_TUBE[0] + 2.0, GL_TUBE[1], 0.0, GL_ZC, GL_R, GL, edge=0.25)
    m.cyl(GL_TUBE[0] + 1.0, GL_TUBE[1] + 1, 0.0, GL_ZC, GL_BORE, None, edge=0.25, carve=True)
    for i in range(6):                                          # grip rings along the middle (the old tube's ribs)
        x = GL_TUBE[0] + 8.0 + i * 2.0
        m.cyl(x, x + 0.75, 0.0, GL_ZC, GL_R + 0.25, BLACK, edge=0.25)
    m.cyl(GL_TUBE[1] - 0.75, GL_TUBE[1], 0.0, GL_ZC, GL_R + 0.25, BLACK, edge=0.25)   # muzzle lip
    return m


def round_model():
    """One 5.56 mm round with its link, lying along x (base at x = 0), centred on y = z = 0."""
    m = forge.Model('round')
    m.part = 'round'
    r = ROUND_R
    m.cyl(0.0, 4.75, 0.0, 0.0, r, BRASS, size=0.25, edge=0.25)
    m.cyl(0.0, 0.5, 0.0, 0.0, r, (160, 124, 52), size=0.25, edge=0.25)
    m.cyl(4.75, 6.25, 0.0, 0.0, r * 0.7, COPPER, size=0.25, edge=0.25)
    m.cyl(6.25, ROUND_LEN, 0.0, 0.0, r * 0.45, GREENTIP, size=0.25, edge=0.25)
    for xa in (1.0, 3.5):                    # the two link loops
        m.box(xa, xa + 0.75, -r - 0.25, r + 0.25, -r - 0.25, r + 0.25, LINK, size=0.25, keep=False)
        m.cyl(xa - 0.25, xa + 1.0, 0.0, 0.0, r * 0.6, BRASS, size=0.25, edge=0.25, carve=False)
    # the link's tongue reaching back to the next round (+y, one pitch): what makes the pieces read as ONE belt
    m.box(2.0, 3.25, r, LINK_PITCH - r, -0.25, 0.25, LINK, size=0.25)
    return m


def tab_model():
    """The belt's starter tab: a flat plate ahead of the first round, the handle a VR hand pinches."""
    m = forge.Model('tab')
    m.part = 'tab'
    m.box(0.0, 6.5, -1.75, 1.25, -0.25, 0.25, TAB, size=0.25)
    m.box(4.5, 6.0, -1.0, 0.5, -0.5, 0.5, None, size=0.25, carve=True)      # a finger hole at the far end
    m.box(0.0, 6.5, 0.75, 1.25, -0.5, 0.5, (150, 146, 132), size=0.25)       # a folded edge: stiff, and it reads
    return m


def spent_model():
    """A spent case (no bullet) and a spent link, for the fire pose."""
    c = forge.Model('case')
    c.part = 'spent_case'
    c.cyl(0.0, 4.75, 0.0, 0.0, ROUND_R, BRASS, size=0.25, edge=0.25)
    c.cyl(4.5, 4.75, 0.0, 0.0, ROUND_R * 0.6, (60, 44, 20), size=0.25, edge=0.25)
    k = forge.Model('link')
    k.part = 'spent_link'
    for xa in (1.0, 3.5):
        k.box(xa, xa + 0.75, -ROUND_R - 0.25, ROUND_R + 0.25, -ROUND_R - 0.25, ROUND_R + 0.25, LINK, size=0.25)
        k.box(xa, xa + 0.75, -ROUND_R, ROUND_R, -ROUND_R, ROUND_R, None, size=0.25, carve=True)
    k.box(1.75, 3.5, -0.25, 0.25, ROUND_R, ROUND_R + 0.25, LINK, size=0.25)
    return c, k


def grenade_model():
    """A 40 mm round, base at x = 0, along x."""
    m = forge.Model('grenade')
    m.part = 'gl_round'
    r = GL_BORE - 0.25
    m.cyl(0.0, 0.75, 0.0, 0.0, r + 0.25, GL_RND, size=0.25, edge=0.25)
    m.cyl(0.0, 3.5, 0.0, 0.0, r, GL_RND, size=0.25, edge=0.25)
    m.cyl(3.5, 7.0, 0.0, 0.0, r, GL_HEAD, size=0.25, edge=0.25)
    m.cyl(4.0, 4.75, 0.0, 0.0, r + 0.01, YELLOW, size=0.25, edge=0.25)
    m.cyl(7.0, 8.0, 0.0, 0.0, r * 0.7, GL_HEAD, size=0.25, edge=0.25)
    return m


# ---------------------------------------------------------------- the belt: a path, links placed along it
# the belt inside the box lies folded, three runs side by side, so all 16 pieces fit with none through another
_FOLDS = [(BOX_MOUTH[1], -6.0), (BOX_MOUTH[1], -14.0), (BOX_MOUTH[1] - 2.0, -14.25), (BOX_MOUTH[1] - 2.0, -7.0),
          (BOX_MOUTH[1] - 4.0, -7.0), (BOX_MOUTH[1] - 4.0, -14.0)]


def _path_points(kind):
    """The belt's centre line, head first, as (y, z) at the rounds' x; kind: 'fed' (in the tray), 'box' (in the box
    with the head hanging out), 'lift' (head held up, half way to the tray)."""
    zc = TRAY_Z + 1.0                       # a round's centre in the tray: its links just clear the floor
    side = RCV_W + 2.0                      # where the belt hangs down the left side, clear of the belt guide
    if kind == 'fed':
        return [(-1.5, zc), (RCV_W + 1.5, zc), (side, zc - 1.5), (side, -4.0)] + _FOLDS
    if kind == 'lift':
        return [(RCV_W + 1.0, TRAY_Z + 5.0), (RCV_W + 3.0, TRAY_Z + 3.0), (side, -2.0)] + _FOLDS
    return [(BOX_MOUTH[1] + 0.75, BOX_MOUTH[2] + 2.5)] + _FOLDS


def belt_mats(kind, box_m=None, x0=ROUND_X0, advance=0.0):
    """A 4x4 per piece (the tab, then the rounds, head first) on the belt path (forge_chain). advance: how far the belt
    has moved into the gun (one LINK_PITCH per shot)."""
    mats = fc.chain_mats(fc.plane_path(_path_points(kind), x0), LINK_PITCH, BELT_LINKS + 1, start=-advance)
    if box_m is not None:
        mats = [box_m @ m for m in mats]
    return mats


def machinegun_rig():
    m = build()
    rig = Rig.from_model(m, 'machinegun')
    rnd, tab = round_model(), tab_model()
    rfaces = [(p, d, c) for _, p, d, c in rnd.faces()]
    tfaces = [(p, d, c) for _, p, d, c in tab.faces()]
    rest = belt_mats('fed')
    # the tab sits one pitch ahead of the head round: the tab template is built along x, flat in x-y
    rig.add_faces('belt_tab', tfaces, rest[0] @ mat_translate((0, -LINK_PITCH * 0.5, 0)))
    c = rest[0] @ np.array([3.0, -LINK_PITCH * 0.5, 0, 1.0])
    rig.free('belt_tab', note='the starter tab: what the hand pinches to lift the belt into the tray',
             pivot=tuple(np.round(c[:3], 3)))
    for i in range(BELT_LINKS):
        name = 'belt_%02d' % i
        rig.add_faces(name, rfaces, rest[i + 1])
        c = rest[i + 1] @ np.array([ROUND_LEN / 2, 0, 0, 1.0])
        rig.free(name, note='round + link %d from the head; placed along the belt path per pose' % i,
                 pivot=tuple(np.round(c[:3], 3)))
    rig.model = m
    rig.templates = {'belt_tab': (tab, rest[0] @ mat_translate((0, -LINK_PITCH * 0.5, 0)))}
    for i in range(BELT_LINKS):
        rig.templates['belt_%02d' % i] = (rnd, rest[i + 1])
    case, link = spent_model()
    rig.add_faces('spent_case', [(p, d, c) for _, p, d, c in case.faces()],
                  mat_translate((ROUND_X0, -4.75, -8.5)) @ mat_rotate((0, 0, 1), -35) @ mat_rotate((0, 1, 0), -25))
    rig.free('spent_case', note='a fired case, falling out under the right side (fire pose only)', pivot=(ROUND_X0 + 2, -4.75, -8.5))
    rig.add_faces('spent_link', [(p, d, c) for _, p, d, c in link.faces()],
                  mat_translate((ROUND_X0, -RCV_W - 2.0, TRAY_Z + 1.0)) @ mat_rotate((1, 0, 0), 30))
    rig.free('spent_link', note='an empty link, out of the right chute (fire pose only)',
             pivot=(ROUND_X0 + 3, -RCV_W - 2.0, TRAY_Z + 1.0))
    rig.templates['spent_case'] = (case, mat_translate((ROUND_X0, -4.75, -8.5)) @ mat_rotate((0, 0, 1), -35) @ mat_rotate((0, 1, 0), -25))
    rig.templates['spent_link'] = (link, mat_translate((ROUND_X0, -RCV_W - 2.0, TRAY_Z + 1.0)) @ mat_rotate((1, 0, 0), 30))
    g = grenade_model()
    rig.templates['gl_round'] = (g, mat_translate((GL_TUBE[0] + 0.5, 0, GL_ZC)))
    rig.add_faces('gl_round', [(p, d, c) for _, p, d, c in g.faces()], mat_translate((GL_TUBE[0] + 0.5, 0, GL_ZC)))
    rig.free('gl_round', note='a 40 mm round: hidden until the hand brings one; loaded = inside the tube',
             pivot=(GL_TUBE[0] + 4.5, 0, GL_ZC))

    rig.fixed('receiver', note='the root: everything hangs off it')
    rig.fixed('feed_tray', 'receiver', 'under the cover; the belt lies on it')
    rig.hinge('feed_cover', COVER_HINGE, (0, 1, 0), (0, 80), 'receiver',
              'hinged at its front; the latch at the back is the grab point; opens rear end up')
    rig.fixed('rear_sight', 'feed_cover', 'rides on the cover')
    rig.fixed('stock', 'receiver')
    rig.fixed('pistol_grip', 'receiver', 'the main hand')
    rig.fixed('trigger_guard', 'receiver')
    rig.hinge('trigger', (34.25, 0, -5.0), (0, 1, 0), (0, 10), 'receiver', 'pulled: swings back about its top')
    rig.slide('charging_handle', (-1, 0, 0), (0, CH_TRAVEL), 'receiver', 'right side; pulled back to rack, then forward')
    rig.slide('bolt', (-1, 0, 0), (0, CH_TRAVEL), 'receiver', 'open bolt: held back when cocked')
    rig.fixed('handguard', 'receiver', 'the off hand rests here')
    rig.slide('barrel', (1, 0, 0), (0, 30), 'receiver', 'quick-change barrel: unlocks and slides forward')
    rig.fixed('front_sight', 'barrel')
    rig.hinge('carry_handle', (58.75, 1.0, 4.0), (1, 0, 0), (-90, 0), 'barrel',
              'folds down to the left, out of the sight line; the barrel-change grab point')
    rig.free('ammo_box', note='detachable: unhooks at its front latch, drops down and out',
             pivot=((BOX[0] + BOX[1]) / 2, (BOX[2] + BOX[3]) / 2, (BOX[4] + BOX[5]) / 2))
    rig.fixed('gl_mount', 'handguard', 'launcher breech block, rail mount')
    rig.fixed('gl_guard', 'gl_mount')
    rig.fixed('gl_sight_base', 'handguard')
    rig.hinge('gl_sight', (64.0, 4.0, -1.5), (1, 0, 0), (-90, 0), 'gl_sight_base',
              'leaf sight: lies along the gun, flips out sideways to stand up for a lob')
    rig.hinge('gl_trigger', (54.25, 0, -9.5), (0, 1, 0), (0, 14), 'gl_mount')
    rig.slide('gl_tube', (1, 0, 0), (0, GL_TRAVEL), 'gl_mount', 'slides forward to open the breech (M203)')
    return rig


# ---------------------------------------------------------------- the reload, as poses
def box_out_mat(t):
    """The box's move off the gun: t = 0 seated, 0.3 unhooked (tilted), 1 down and away."""
    tilt = mat_rotate((1, 0, 0), 18 * min(1.0, t / 0.3), (45, BOX[3], -5.0))
    drop = mat_translate((0, 6 * max(0.0, t - 0.3) / 0.7, -14 * max(0.0, t - 0.3) / 0.7))
    return drop @ tilt


def belt_path3d(kind, x0=ROUND_X0):
    return fc.plane_path(_path_points(kind), x0)


def belt_pose_from_path(pose, path3d, box_m=None, advance=0.0):
    """Belt pieces on any 3D path (a blended one in the film), as rig values."""
    mats = fc.chain_mats(path3d, LINK_PITCH, BELT_LINKS + 1, start=-advance)
    if box_m is not None:
        mats = [box_m @ m for m in mats]
    rest = belt_mats('fed')
    pose['belt_tab'] = mats[0] @ mat_translate((0, -LINK_PITCH * 0.5, 0)) @ np.linalg.inv(
        rest[0] @ mat_translate((0, -LINK_PITCH * 0.5, 0)))
    for i in range(BELT_LINKS):
        pose['belt_%02d' % i] = mats[i + 1] @ np.linalg.inv(rest[i + 1])
    return pose


def _belt_pose(pose, kind, box_m=None, advance=0.0):
    pose['_belt'] = (kind, box_m, advance)        # kept so the film can blend the belt by its path
    mats = belt_mats(kind, box_m, advance=advance)
    rest = belt_mats('fed')
    pose['belt_tab'] = mats[0] @ mat_translate((0, -LINK_PITCH * 0.5, 0)) @ np.linalg.inv(
        rest[0] @ mat_translate((0, -LINK_PITCH * 0.5, 0)))
    for i in range(BELT_LINKS):
        pose['belt_%02d' % i] = mats[i + 1] @ np.linalg.inv(rest[i + 1])
    return pose


def poses():
    """The reload, step by step, plus firing frames. Each pose: (name, {part: value or 4x4, '_hide': [...]})."""
    P = []
    hide_gl = ['gl_round', 'belt_tab', 'spent_case', 'spent_link']   # the tab is only out while a fresh belt goes in
    P.append(('idle', {'_hide': hide_gl}))
    # a shot: trigger back, the head round stripped into the gun (hidden), the belt one link along, a case out of
    # the bottom port and a link out of the right chute
    p = _belt_pose({'trigger': 10, 'bolt': 0}, 'fed', None, advance=LINK_PITCH)
    p['_hide'] = ['gl_round', 'belt_tab', 'belt_00']
    P.append(('fire', p))
    P.append(('cover_open', {'feed_cover': 78, '_hide': hide_gl}))
    # the old belt end lifted out of the tray first (by its last round), so the box can come away clean
    p = _belt_pose({'feed_cover': 78}, 'lift', None)
    p['_hide'] = hide_gl
    P.append(('old_belt_out', p))
    p = _belt_pose({'feed_cover': 78}, 'box', box_out_mat(1.0))
    p['ammo_box'] = box_out_mat(1.0)
    p['_hide'] = hide_gl + ['belt_%02d' % i for i in range(BELT_LINKS)] + ['belt_tab']
    P.append(('box_out', p))
    p = _belt_pose({'feed_cover': 78}, 'box', box_out_mat(0.55))
    p['ammo_box'] = box_out_mat(0.55)
    p['_hide'] = ['gl_round']
    P.append(('box_coming_in', p))
    p = _belt_pose({'feed_cover': 78}, 'box', None)
    p['_hide'] = ['gl_round']
    P.append(('box_in', p))
    p = _belt_pose({'feed_cover': 78}, 'lift', None)
    p['_hide'] = ['gl_round']
    P.append(('belt_lifted', p))
    p = _belt_pose({'feed_cover': 78}, 'fed', None)
    p['_hide'] = ['gl_round']
    P.append(('belt_in_tray', p))
    P.append(('cover_closed', {'_hide': hide_gl}))
    P.append(('handle_back', {'charging_handle': CH_TRAVEL, 'bolt': CH_TRAVEL, '_hide': hide_gl}))
    P.append(('handle_home', {'bolt': CH_TRAVEL, '_hide': hide_gl}))
    P.append(('gl_open', {'gl_tube': GL_TRAVEL, 'bolt': CH_TRAVEL, '_hide': hide_gl}))
    P.append(('gl_round_in', {'gl_tube': GL_TRAVEL, 'bolt': CH_TRAVEL, 'gl_round': mat_translate((GL_TRAVEL - 4.0, 0, 0)), '_hide': ['belt_tab']}))
    P.append(('gl_loaded', {'gl_tube': GL_TRAVEL, 'bolt': CH_TRAVEL, 'gl_round': mat_translate((GL_TRAVEL, 0, 0)), '_hide': ['belt_tab']}))
    P.append(('gl_closed', {'bolt': CH_TRAVEL, '_hide': hide_gl}))
    # the barrel change: the carry handle is the grip, the barrel group slides out forward (the gas tube runs in its
    # own channel through the handguard, so nothing collides); and the handle folded out of the sight line
    P.append(('barrel_change', {'barrel': 30.0, 'bolt': CH_TRAVEL, '_hide': hide_gl}))
    P.append(('handle_folded', {'carry_handle': -90.0, '_hide': hide_gl}))
    for name, p in P:                   # the leaf sight lies folded out of the way except while the launcher is used
        if not name.startswith('gl_'):
            p.setdefault('gl_sight', -90)
        if name != 'fire':
            h = p.setdefault('_hide', [])
            for x in ('spent_case', 'spent_link'):
                if x not in h:
                    h.append(x)
    return P


def solids(rig):
    """Each part's cells (forge_rig.Occupancy) in its rest frame, for the collision check."""
    from forge_rig import Occupancy
    out = {}
    for part in rig.order:
        if part in rig.templates:
            t, rest = rig.templates[part]
            out[part] = Occupancy(t, t.faces()[0][0] if t.faces() else part, rest)
        else:
            out[part] = Occupancy(rig.model, part)
    return out


# parts built to sit inside or against each other (not a fault when they touch)
NESTED = [('ammo_box', 'belt_%02d' % i) for i in range(BELT_LINKS)] + \
         [('belt_%02d' % i, 'belt_%02d' % (i + 1)) for i in range(BELT_LINKS - 1)] + \
         [('belt_tab', 'belt_00'), ('gl_round', 'gl_tube'), ('gl_round', 'gl_mount'), ('spent_link', 'receiver')]


# the reload as a film: (pose, frames to get there from the one before)
TIMELINE = [('idle', 3), ('cover_open', 6), ('old_belt_out', 4), ('box_out', 7), ('box_coming_in', 6), ('box_in', 4), ('belt_lifted', 6),
            ('belt_in_tray', 6), ('cover_closed', 6), ('handle_back', 4), ('handle_home', 4), ('gl_open', 5),
            ('gl_round_in', 5), ('gl_loaded', 4), ('gl_closed', 5), ('idle', 3)]

# MD3 surfaces: one per part, except these groups (each still moves piece by piece in every frame). Keeps the export
# under the engine's 32 surfaces that MODELDEF SurfaceSkin can address (found in QuestZDoom 17.3, iteration 28).
GROUPS = {'belt': ['belt_tab'] + ['belt_%02d' % i for i in range(BELT_LINKS)], 'spent': ['spent_case', 'spent_link']}
