# Storm and fog

Code: `WRStorm.cpp`. Everything is drawn by shaders made there; no pack, no download. It belongs to the realistic look only, the low-poly look keeps its old flakes.

| Part | What it is |
|---|---|
| Falling snow | One mesh of cards for each of four depths (3, 12, 34 and 85 m wide around the lens). The graphics card moves them; lamps light them. They are drawn out along the way they fly. |
| Loose snow on the ground | Four thin sheets, 3 to 47 cm above the ground, torn into streaks that run with the wind. |
| Snow off roofs | `AddRoofSnow`: six cards behind every ridge and flat roof of `WRBuildings.cpp`, streaming with the gusts. Follows the slider for snow over the ground. |
| Banks of fog | A box of volume fog that goes with the lens. Noise in it drifts with the wind and hides trees and lights for a while. Thinner within 9 m of the lens, so faces stay readable. |
| Even fog | The height fog as before. New: near air shines in the haze color too (`VolumetricFogEmissive`), otherwise thick air is only dark. |
| Snow on people | An overlay on clothes, hats and hair (never the face) that gathers outside and melts inside. |
| Gusts | One value, `Gust`, for snow, ground, fog and the volume of the wind. |
| Calm | When the sound goes quiet (`bHush`), the wind dies, fewer flakes fall, slowly and straight, the air darkens and the even fog closes in over about three seconds. As deep as the `depth` of that quiet in `data/sound.json`. |
| Until it is ready | The old snow stays until every shader has compiled. The log then says "Storm: the shaders are good"; after 60 seconds without that it warns. |

- **Wind** blows towards `StormWind()` (-0.88, 0.475). A model with snow plastered on its -X side stands at yaw 151 to agree with it.
- **Rooms** stay clear: `dry` boxes in `scenes.json` and in the intros, the rooms of a walk (`WalkDry`), the bus (`SnowBus`) and the inside of the party's car. A new room needs a `dry` box or it snows and fogs inside.
- **How much**: `SnowTarget` and `FogTarget`, set by the weather and by the intros, as before.
- **Sliders**: page Weather of the F8 menu. "New storm: No" shows the old snow, to compare.
- **Without Unreal**: `NODE_PATH=$(npm root -g) node tools/storm/preview.js /tmp/out gust=1 calm=0 t=1,2,3` draws the same shader text on a made-up road. The code between `//<name>` marks in `WRStorm.cpp` must stay readable for HLSL and GLSL: write `1.0`, not `1`.
- **Test pictures**: `tools/storm/sheet.txt` with `-WRScript=`.
