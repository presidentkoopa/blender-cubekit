# Writes this folder's MODELDEF.txt and zscript.txt from the rig (forge_md3.modeldef): five actor classes on one
# MD3, each drawing only its layer's surfaces at its own pose. python3 make_layers.py
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..'))
sys.path.insert(0, os.path.join(HERE, '..', '..', '..', '..'))
import forge_md3          # noqa: E402
import machinegun as mg   # noqa: E402

rig = mg.machinegun_rig()
names = [n for n, _ in mg.poses()]
belt = ['belt_tab'] + ['belt_%02d' % i for i in range(mg.BELT_LINKS)]
moving = ['feed_cover', 'rear_sight', 'ammo_box'] + belt + ['charging_handle', 'bolt', 'gl_tube', 'gl_round']
gun = [p for p in rig.order if p not in moving]
place = ['Scale 1.0 1.0 1.0', 'PitchOffset 34.6']
L = [('MGLG', 'RQMG', gun, 'idle'), ('MGLC', 'RQMC', ['feed_cover', 'rear_sight'], 'cover_open'),
     ('MGLB', 'RQMB', ['ammo_box'] + belt, 'belt_lifted'), ('MGLH', 'RQMH', ['charging_handle', 'bolt'], 'handle_back'),
     ('MGLT', 'RQMT', ['gl_tube', 'gl_round'], 'gl_round_in')]
md, zs = '', 'version "4.14"\n'
for cls, spr, parts, pose in L:
    md += forge_md3.modeldef(rig, cls, 'models/mghud', 'machinegun_hud', place, [(spr, parts, [('A', names.index(pose))])],
                             groups=mg.GROUPS)
    zs += 'class %s : Actor { Default { +NOGRAVITY; +NOBLOCKMAP; Radius 4; Height 4; } States { Spawn: %s A -1; Stop; } }\n' % (cls, spr)
zs += '''// five actors on one spot, each drawing only its layer's surfaces (SurfaceSkin clear for the rest), each at its own
// frame: the gun at rest, the cover up, the belt lifted, the handle back, the launcher open with a round going in
class MGLShow : EventHandler
{
	override void WorldTick()
	{
		if (level.maptime != 5) return;
		let p = players[consoleplayer].mo;
		Vector2 at = p.pos.xy + Actor.AngleToVector(p.angle, 95);
		static const Name CL[] = {'MGLG', 'MGLC', 'MGLB', 'MGLH', 'MGLT'};
		for (int i = 0; i < 5; i++) { let a = Actor.Spawn(CL[i], (at, p.pos.z + 38), NO_REPLACE); if (a) a.angle = p.angle + 90; }
	}
}
'''
open(os.path.join(HERE, 'MODELDEF.txt'), 'w').write(md)
open(os.path.join(HERE, 'zscript.txt'), 'w').write(zs)
print('layers: %d classes' % len(L))
