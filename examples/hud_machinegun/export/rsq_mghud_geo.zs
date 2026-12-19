// written by CubeKit forge_md3.zscript_geo from examples/hud_machinegun (CubeKit). Units and frame: the exported MD3's own.
class RSQ_MGHudGeo abstract play
{
	// barrel: slide - quick-change barrel: unlocks and slides forward
	static const double BARREL_AXIS[] = {0.8231, 0.0000, -0.5678};
	const BARREL_MIN = 0.000;	// units
	const BARREL_MAX = 30.000;
	// bolt: slide - open bolt: held back when cocked
	static const double BOLT_AXIS[] = {-0.8231, 0.0000, 0.5678};
	const BOLT_MIN = 0.000;	// units
	const BOLT_MAX = 12.000;
	const BOLT_RAMP_FRAMES = 7;	// ramp frame k = value 0.000 + k * 2.000
	// trigger: hinge - pulled: swings back about its top
	static const double TRIGGER_PIVOT[] = {26.205, 0.000, -22.330};
	static const double TRIGGER_AXIS[] = {0.0000, 1.0000, 0.0000};
	const TRIGGER_MIN = 0.000;	// degrees
	const TRIGGER_MAX = 10.000;
	const TRIGGER_RAMP_FRAMES = 3;	// ramp frame k = value 0.000 + k * 5.000
	// feed_cover: hinge - hinged at its front; the latch at the back is the grab point; opens rear end up
	static const double FEED_COVER_PIVOT[] = {42.918, 0.000, -22.318};
	static const double FEED_COVER_AXIS[] = {0.0000, 1.0000, 0.0000};
	const FEED_COVER_MIN = 0.000;	// degrees
	const FEED_COVER_MAX = 80.000;
	const FEED_COVER_RAMP_FRAMES = 9;	// ramp frame k = value 0.000 + k * 10.000
	// charging_handle: slide - right side; pulled back to rack, then forward
	static const double CHARGING_HANDLE_AXIS[] = {-0.8231, 0.0000, 0.5678};
	const CHARGING_HANDLE_MIN = 0.000;	// units
	const CHARGING_HANDLE_MAX = 12.000;
	const CHARGING_HANDLE_RAMP_FRAMES = 7;	// ramp frame k = value 0.000 + k * 2.000
	// gl_tube: slide - slides forward to open the breech (M203)
	static const double GL_TUBE_AXIS[] = {0.8231, 0.0000, -0.5678};
	const GL_TUBE_MIN = 0.000;	// units
	const GL_TUBE_MAX = 11.000;
	const GL_TUBE_RAMP_FRAMES = 6;	// ramp frame k = value 0.000 + k * 2.200
	// carry_handle: hinge - folds down to the left, out of the sight line; the barrel-change grab point
	static const double CARRY_HANDLE_PIVOT[] = {51.482, -1.000, -28.834};
	static const double CARRY_HANDLE_AXIS[] = {-0.8231, 0.0000, 0.5678};
	const CARRY_HANDLE_MIN = -90.000;	// degrees
	const CARRY_HANDLE_MAX = 0.000;
	// gl_sight: hinge - leaf sight: lies along the gun, flips out sideways to stand up for a lob
	static const double GL_SIGHT_PIVOT[] = {52.681, -4.000, -36.342};
	static const double GL_SIGHT_AXIS[] = {-0.8231, 0.0000, 0.5678};
	const GL_SIGHT_MIN = -90.000;	// degrees
	const GL_SIGHT_MAX = 0.000;
	// gl_trigger: hinge
	static const double GL_TRIGGER_PIVOT[] = {40.112, 0.000, -37.391};
	static const double GL_TRIGGER_AXIS[] = {0.0000, 1.0000, 0.0000};
	const GL_TRIGGER_MIN = 0.000;	// degrees
	const GL_TRIGGER_MAX = 14.000;
	static const double GRAB_BARREL_CHANGE[] = {50.483, 0.000, -17.514};	// on carry_handle (at rest)
	static const double GRAB_BELT_IN_TRAY[] = {34.402, 2.375, -17.051};	// on belt_tab (at rest)
	static const double GRAB_BELT_LIFTED[] = {34.402, 2.375, -17.051};	// on belt_tab (at rest)
	static const double GRAB_BOX_COMING_IN[] = {30.284, -5.750, -31.826};	// on ammo_box (at rest)
	static const double GRAB_BOX_IN[] = {30.284, -5.750, -31.826};	// on ammo_box (at rest)
	static const double GRAB_BOX_OUT[] = {30.284, -5.750, -31.826};	// on ammo_box (at rest)
	static const double GRAB_COVER_CLOSED[] = {32.529, 0.000, -12.722};	// on feed_cover (at rest)
	static const double GRAB_COVER_OPEN[] = {21.956, 0.000, -6.035};	// on feed_cover (at rest)
	static const double GRAB_FIRE[] = {56.768, -3.900, -40.984};	// on handguard (at rest)
	static const double GRAB_GL_CLOSED[] = {57.532, 0.000, -53.964};	// on gl_tube (at rest)
	static const double GRAB_GL_LOADED[] = {57.532, 0.000, -53.964};	// on gl_tube (at rest)
	static const double GRAB_GL_OPEN[] = {57.532, 0.000, -53.964};	// on gl_tube (at rest)
	static const double GRAB_GL_ROUND_IN[] = {49.231, -2.250, -43.985};	// on gl_round (at rest)
	static const double GRAB_HANDLE_BACK[] = {38.986, 5.500, -25.376};	// on charging_handle (at rest)
	static const double GRAB_HANDLE_FOLDED[] = {56.768, -3.900, -40.984};	// on handguard (at rest)
	static const double GRAB_HANDLE_HOME[] = {38.986, 5.500, -25.376};	// on charging_handle (at rest)
	static const double GRAB_IDLE[] = {56.768, -3.900, -40.984};	// on handguard (at rest)
	static const double GRAB_OLD_BELT_OUT[] = {35.098, -0.250, -16.923};	// on belt_00 (at rest)
}
