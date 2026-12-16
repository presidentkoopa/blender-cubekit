# Forge from a sprite: a cube model built from ONE side-view picture (a pickup sprite, an icon, a piece of pixel art).
# No Blender in here; it returns a forge.Model, so forge_bl / forge_run build and render it like any other design.
#
# presidentkoopa, 2026-12-16, on a 44 pixel cannon sprite: "we could have blown those up, added more detail, and made
# those the hud meshes ... find a way to cut down the cube size and add more per area."
#
# Three steps:
#   1. Blow up. The picture is enlarged with Scale2x (pixel-art enlarging: edges stay crisp, diagonals smooth out),
#      `times` times, so one sprite pixel becomes 2, 4 or 8 small cubes across.
#   2. Body. A side view has no depth, so each vertical run of pixels is given one: an ellipse, `round` x as deep as
#      the run is tall. 1.0 makes a barrel, a ball or a bottle truly round; 0.5 suits flat things such as rifles.
#   3. Cubes. Every enlarged pixel is a quarter cube. Wherever a whole 4 x 4 x 4 block is full and one colour it is
#      joined into ONE whole cube, so flat stretches come out in big cubes and edges, curves and details in small ones.
#
# Optional: `colours` cuts the picture to that many colours first (fewer colours = more joined cubes and far fewer
# faces), `dither` breaks the hard bands that leaves into a checker of the two neighbouring tones, and `part_mask` is
# a second picture, same size as the sprite, painted in flat colours that name the parts (see PARTS below).
import math

import forge

try:
    from PIL import Image
except ImportError:                     # Blender's Python has no Pillow; forge_sprite is run outside it or with it installed
    Image = None


def scale2x(px, w, h):
    """One Scale2x pass over a list of w * h values (anything comparable; None = empty)."""
    def get(x, y):
        return px[min(w - 1, max(0, x)) + min(h - 1, max(0, y)) * w]
    out = [None] * (4 * w * h)
    for y in range(h):
        for x in range(w):
            p, a, b, c, d = get(x, y), get(x, y - 1), get(x + 1, y), get(x - 1, y), get(x, y + 1)
            e0 = e1 = e2 = e3 = p
            if c != b and a != d:
                e0 = a if c == a else p
                e1 = a if a == b else p
                e2 = d if c == d else p
                e3 = d if d == b else p
            o = 2 * x + 2 * y * 2 * w
            out[o], out[o + 1], out[o + 2 * w], out[o + 2 * w + 1] = e0, e1, e2, e3
    return out, 2 * w, 2 * h


def _reduce(px, w, h, colours, dither):
    """Cut the opaque pixels to `colours` colours, dithered or not. Empty pixels stay empty."""
    im = Image.new('RGB', (w, h))
    im.putdata([p or (0, 0, 0) for p in px])
    q = im.quantize(colors=colours, method=Image.Quantize.MEDIANCUT,
                    dither=Image.Dither.FLOYDSTEINBERG if dither else Image.Dither.NONE).convert('RGB')
    return [c if p is not None else None for p, c in zip(px, q.getdata())]


def model(sprite, name, round=1.0, times=2, colours=None, dither=False, flip=False, part_mask=None, parts=None,
          alpha=128):
    """A forge.Model from a side-view picture.

    sprite: path of a picture with transparency. Its left is the model's -x; flip=True mirrors it (muzzle to +x).
    round: depth of each vertical run as a share of its height (1.0 round, 0.5 half as deep as tall); one number,
        or {'part name': number} to give parts their own (a round barrel on a flat grip). A run stops where the
        next part begins, so a grip under a barrel does not swell into it.
    times: Scale2x passes (0 = one quarter cube per sprite pixel, 2 = sixteen per pixel across the side).
    colours, dither: cut to that many colours before building (None keeps every colour of the sprite).
    part_mask, parts: PARTS: a picture the sprite's size and {(r, g, b): 'part name'}; pixels of a listed colour go
        to that part, everything else to 'body'. Each part becomes its own Blender object.
    One main cube is 4 enlarged pixels: with times=2 that is exactly one sprite pixel.
    """
    if Image is None:
        raise RuntimeError('forge_sprite needs Pillow (pip install pillow)')
    im = Image.open(sprite).convert('RGBA')
    mask = Image.open(part_mask).convert('RGB') if part_mask else None
    if flip:
        im = im.transpose(Image.FLIP_LEFT_RIGHT)
        mask = mask.transpose(Image.FLIP_LEFT_RIGHT) if mask else None
    w, h = im.size
    px = [(r, g, b) if a >= alpha else None for (r, g, b, a) in im.getdata()]
    pm = [(parts or {}).get(c, 'body') for c in mask.getdata()] if mask else ['body'] * (w * h)
    src = list(range(w * h))                    # which sprite pixel an enlarged pixel came from: one id per pixel
    w0 = w
    for _ in range(times):
        px, w2, h2 = scale2x(px, w, h)
        pm, _, _ = scale2x(pm, w, h)
        src = [src[(x // 2) + (y // 2) * w] for y in range(h2) for x in range(w2)]
        w, h = w2, h2
    if colours:
        px = _reduce(px, w, h, colours, dither)
    m = forge.Model(name)
    ids = {}
    deepest = 0
    for x in range(w):
        y = 0
        while y < h:
            if px[x + y * w] is None:
                y += 1
                continue
            r = y
            while r < h and px[x + r * w] is not None and pm[x + r * w] == pm[x + y * w]:
                r += 1                          # a run ends at the shape's edge or where the next part begins
            rad = (r - y) / 2.0
            rnd = round.get(pm[x + y * w], round.get('body', 1.0)) if isinstance(round, dict) else round
            for yy in range(y, r):
                off = yy + 0.5 - (y + rad)
                n = max(1, int(math.floor(rnd * math.sqrt(max(0.0, rad * rad - off * off)) + 0.5)))
                deepest = max(deepest, n)
                i = x + yy * w
                cid = ids.setdefault(src[i], m.new_id())
                for q in range(-n, n):
                    m.put_q(x, q, h - 1 - yy, px[i], cid=cid, part=pm[i])
            y = r
    joined = join_blocks(m)
    m.notes.append('forge_sprite: %s, %d x %d after enlarging (sprite %d wide), up to %d quarter cubes deep each '
                   'side, %d blocks joined into whole cubes' % (sprite, w, h, w0, deepest, joined))
    return m


def join_blocks(m):
    """Every main cell that is full (64 quarter cubes), one colour and one part becomes one whole cube."""
    joined = 0
    for cell in list(m.fine):
        sub = m.fine[cell]
        if len(sub) != forge.FINE ** 3:
            continue
        vals = list(sub.values())
        if all(v[0] == vals[0][0] and v[2] == vals[0][2] for v in vals):
            m.full[cell] = [vals[0][0], vals[0][1], vals[0][2]]
            del m.fine[cell]
            joined += 1
    return joined
