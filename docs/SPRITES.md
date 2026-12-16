# Forge from a sprite: a cube model out of one side-view picture

`forge_sprite.py` turns a single side-view picture (a pickup sprite, an inventory icon, a piece of pixel art) into a
forge model in mixed cube sizes. It is for the things a game only ever drew from the side: there is no front view to
model from, but the side view already holds the shape, the colours and the shading the game's artist chose.

Asked for by presidentkoopa on 2026-12-16, after a 44 pixel cannon sprite came out as a round cube cannon: *"we could
have blown those up, added more detail, and made those the hud meshes ... find a way to cut down the cube size and add
more per area."*

![the example hand cannon](../examples/sprite/renders/front34.png)

## What it does

1. **Blow up.** The picture is enlarged with Scale2x, `times` times. Scale2x is pixel-art enlarging: edges stay
   crisp and diagonals smooth out, where ordinary enlarging would blur or leave big stair steps. With `times=2`, one
   sprite pixel is 4 small cubes across.
2. **Body.** A side view has no depth, so each vertical run of pixels gets one: an ellipse, `round` times as deep as
   the run is tall. `1.0` makes barrels, balls and bottles truly round. `0.5` suits flat things such as rifles.
3. **Cubes.** Every enlarged pixel is a quarter cube. Wherever a whole 4 x 4 x 4 block is full, one colour and one
   part, it is joined into one whole cube. Flat stretches come out in big cubes; edges, curves and details in small
   ones. With `times=2` a whole cube is exactly one pixel of the sprite.

## A design file

```python
import forge_sprite

def build():
    return forge_sprite.model('hand_cannon.png', 'hand_cannon',
                              round={'body': 1.0, 'grip': 0.6}, times=2, colours=24, dither=True,
                              part_mask='hand_cannon_parts.png', parts={(255, 0, 0): 'grip'})
```

It is built and rendered like every forge design: `python forge_make.py <blend folder> <render folder> <design.py>`.
`examples/sprite/` is a complete one; `make_sprite.py` draws its sprite, so the example carries no game art.

| Setting | What it changes |
| --- | --- |
| `round` | Depth as a share of height: one number, or one per part. |
| `times` | Scale2x passes. 0 keeps one quarter cube per pixel, 2 is the usual, 3 for a small sprite seen close. |
| `colours` | Cuts the picture to that many colours first. Fewer colours join far more cubes, so far fewer faces. |
| `dither` | With `colours`: breaks the hard bands that leaves into a mix of the two neighbouring tones. |
| `flip` | Mirrors the picture, for a sprite drawn muzzle-left. |
| `part_mask`, `parts` | A second picture the sprite's size, painted in flat colours, and which colour is which part. |

## Parts

A sprite is one flat picture, so the model is one `body` unless a part mask says otherwise. Paint a copy of the sprite
in flat colours (the magazine red, the grip green) and list them in `parts`. Each part becomes its own object, as in
every forge model. A depth run also stops where the next part begins, so a grip under a barrel is rounded on its own
and does not swell into the barrel.

## Limits

- Depth is guessed from the outline. A shape that is wide but thin (a blade, a wing) or thick but short needs its own
  `round`, or a part of its own.
- Only what the side view shows exists. The far side is a mirror of the near one; nothing is modelled on top or
  underneath beyond the shape's own roundness.
- A sprite's painted shading is kept, and the model is unlit, so the shading wraps round the body as bands. Cut the
  colours and dither if the bands read too hard.
- Sprites out of a game are that game's art. Keep them, and the models made from them, in the game's own project.

## Check

`python tests/run_sprite.py` builds the example without Blender and checks its cubes, parts and roundness.
