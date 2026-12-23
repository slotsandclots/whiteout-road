# Avalanche and Ice Road recheck, wip/snow-intros-real (preview, data, rebuilt scenes)
Fixed: shin eggs, floating window, Priya's pose, glasses, palms, case, truck, guard bars, Joss's head. Partly: slide (blocks still show at 30.8 s), hurt or buried, similar cab profiles. Open: radio display. Ice surface and cab light need Unreal.
Must fix
1. Avalanche, first close-up in play (calculated): "Shh. That's eight breathing" is filmed from behind Priya's head. GetFocusView (WRCine.cpp:157 on) takes the first clear angle and ignores where the face points; a held pose allows only a 28 degree glance. Prefer clear angles that show the face; for Priya -70 is clear. Camera code, also sent to the camera thread.
2. Ice Road footwell, 83.7-85.8 s (seen): doesn't read as water, but as a black floor with white blocks. Waterline climbing the boot, ripples, one floating object.
Should fix
Priya hides Dale's head at "Walt was in it", 57.7-61.3 s: stop near y 60 instead of 140 (intro_avalanche.json:847). Priya is outside when the slide hits and stands unhurt at 46 s: snow, a limp, a bad arm. Opening wide in play: player is a headless strip at the right edge, y 176 to about 230 (scenes.json:1205). Shore 75.7 s: Dale tiny when shouting "Stay off it!", bring him nearer. Truck points left until 71.9 s, right at 78.9 s.
Endings: Avalanche works mostly by sound; add one visible sign, a floorboard lifting with the knocks. Ice Road: the break reads, Joss's last look works.
Not in the sheet, render before sign-off: 40.7-48.0, 59.1-64.0, 78.9-83.7 s.
Works: Priya's crouch, backs at the window, the final hall group, the shore's depth, Joss's close-ups.
