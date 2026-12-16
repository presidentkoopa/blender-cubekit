# Proof: a cannon from a 44 x 14 pixel pickup sprite

![the sprite, enlarged 8x, and the model made from it](sprite_to_model.png)

`cannon_pickup_sprite.png` is the Cannon's floor pickup from *Doom: The Golden Souls* (sprite CNWD A), 44 x 14 pixels.
`cannon_design.py` is the whole design: `forge_sprite.model(sprite, 'gs1_cannon', round=1.0, times=2)`.
Out came 3,942 whole cubes, 7,870 half cubes and 4,896 quarter cubes: 7,657 faces, with every colour of the sprite kept.

The sprite is Golden Souls' own art (the mod is by Batandy and its contributors) and is here only to show what the
tool was first run on. If game art should stay out of this repo, delete this folder: nothing else depends on it.
