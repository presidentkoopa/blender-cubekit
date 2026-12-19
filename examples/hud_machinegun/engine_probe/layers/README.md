# Layers probe: one MD3, five actors, five frames at once

`MODELDEF.txt` (written by `forge_md3.modeldef`) gives five actor classes the same `machinegun_hud.md3`, each showing
only its own surfaces (every other surface skinned with a clear `rsr_clear.png`, as BD22 VR Reloaded's
`MODELDEF.rsr` already splits `Machinegun_rsr.md3` into gun and box), each at its own frame: the gun at rest, the
cover up, the belt lifted, the charging handle back, the launcher open with a round going in. Spawned on one spot
they make one gun with every hand-driven part in a different place: what a VR reload needs (a PSprite layer per
part, each layer's frame from its hand). Result: `../../renders/i28_engine_layers_qzdoom17.3.png`.

To regenerate after a model change: `python3 make_layers.py`. To run: copy `export/machinegun_hud.md3`, `machinegun_hud.png` and `rsr_clear.png` to `models/mghud/` beside these
three files, zip, and load after doom2.wad in QuestZDoom 17.3.
