# The smallest forge_sprite design: a hand cannon from a 40 x 14 pixel sprite (make_sprite.py draws it).
#   blender -b --factory-startup --python forge_run.py -- examples/sprite/hand_cannon_design.py out/hand_cannon.blend out/renders
import os
import forge_sprite

HERE = os.path.dirname(os.path.abspath(__file__))
ROUND = {'body': 1.0, 'grip': 0.6}      # the barrel is round, the grip flatter
TIMES = 2                   # one sprite pixel = one main cube = 4 quarter cubes across
COLOURS = 24                # fewer colours, bigger joined cubes
PARTS = {(255, 0, 0): 'grip'}


def build():
    return forge_sprite.model(os.path.join(HERE, 'hand_cannon.png'), 'hand_cannon', round=ROUND, times=TIMES,
                              colours=COLOURS, dither=True, part_mask=os.path.join(HERE, 'hand_cannon_parts.png'),
                              parts=PARTS)
