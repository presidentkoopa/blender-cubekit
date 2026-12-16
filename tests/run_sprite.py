# forge_sprite without Blender: the example sprite becomes a model, round where it should be, in parts, with joined cubes.
#   python tests/run_sprite.py
import os
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "examples", "sprite"))
import forge_sprite  # noqa: E402
import hand_cannon_design as d  # noqa: E402

px, w, h = forge_sprite.scale2x([1, None, None, 1], 2, 2)
assert (w, h) == (4, 4) and px.count(1) == 8, "scale2x keeps a diagonal's area"
m = d.build()
c = m.counts()
parts = set(v[2] for v in m.full.values()) | set(v[2] for s in m.fine.values() for v in s.values())
ys = [cell[1] for cell in list(m.full) + list(m.fine)]
zs = [cell[2] for cell in list(m.full) + list(m.fine)]
print("SPRITE cubes whole %d, quarter %d; parts %s; depth %d cells, height %d cells; faces %d" %
      (c[1.0], c[0.25], sorted(parts), max(ys) - min(ys) + 1, max(zs) - min(zs) + 1, len(m.faces())))
assert c[1.0] > 0 and c[0.25] > 0, "both big and small cubes"
assert parts == {"body", "grip"}, parts
assert abs((max(ys) - min(ys) + 1) - 10) <= 1, "a 10 pixel tall muzzle is about 10 cubes deep when round"
print("SPRITE ok")
