# The first real use of forge_sprite: the Cannon of Doom: The Golden Souls, from its own 44 x 14 pixel pickup sprite.
#   blender -b --factory-startup --python forge_run.py -- examples/sprite/proof_golden_souls_cannon/cannon_design.py out/cannon.blend out/renders
import os
import forge_sprite

HERE = os.path.dirname(os.path.abspath(__file__))


def build():
    return forge_sprite.model(os.path.join(HERE, 'cannon_pickup_sprite.png'), 'gs1_cannon', round=1.0, times=2)
