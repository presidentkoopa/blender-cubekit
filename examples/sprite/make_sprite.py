# Draws the example's own sprite, a little hand cannon 40 x 14 pixels, and its part mask, so the example ships no
# game art. Run once: python examples/sprite/make_sprite.py
import os
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
W, H = 40, 14
IRON = [(22, 22, 26), (52, 54, 60), (120, 124, 132), (176, 180, 188), (120, 124, 132), (70, 72, 80), (40, 41, 47),
        (26, 26, 30)]                                   # top to bottom: a lit round barrel
BRASS, WOOD, WOOD_D = (214, 160, 52), (132, 78, 38), (88, 48, 22)
im = Image.new('RGBA', (W, H), (0, 0, 0, 0))
mask = Image.new('RGB', (W, H), (0, 0, 0))
for x in range(8, 38):                                  # barrel, rows 1..8
    for i, c in enumerate(IRON):
        im.putpixel((x, 1 + i), c + (255,))
for x in (12, 13, 30, 31):                              # two brass bands
    for i in range(8):
        k = (0.45, 0.7, 1.0, 1.15, 1.0, 0.75, 0.55, 0.45)[i]
        im.putpixel((x, 1 + i), tuple(min(255, int(v * k)) for v in BRASS) + (255,))
for x in range(36, 40):                                 # flared muzzle, rows 0..9
    for y in range(0, 10):
        im.putpixel((x, y), IRON[min(7, max(0, y - 1))] + (255,))
for y in range(2, 8):                                   # rounded breech
    im.putpixel((7, y), IRON[y - 1] + (255,))
for y in range(8, 14):                                  # grip, leaning back
    for x in range(11 - (y - 8) // 2, 16 - (y - 8) // 2):
        im.putpixel((x, y), (WOOD_D if (x + y) % 3 == 0 else WOOD) + (255,))
        mask.putpixel((x, y), (255, 0, 0))
im.save(os.path.join(HERE, 'hand_cannon.png'))
mask.save(os.path.join(HERE, 'hand_cannon_parts.png'))
