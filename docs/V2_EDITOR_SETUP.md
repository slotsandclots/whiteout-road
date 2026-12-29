# Whiteout Road v2 — Vertical Slice Editor Setup Guide (UE 5.9)

This branch (`v2/vertical-slice`) reboots **Whiteout Road** around **real Unreal Engine 5.9 workflows** instead of C++ box-building and hand-typed bone math.

- **Premise:** Winter road-trip survival drama (*Pacific Drive* meets *Until Dawn*) with a subtle, slow-burn supernatural undercurrent.
- **Vertical Slice Scope:** 1 opening (**The Wreck**), 1 hero drivable vehicle (**Minivan**, 4 passenger seats), the **6 core companions** (Walt, Mara, Dale, Irene, Toby, Vivian), and **Day 1 → Night 1** on a single snowy mountain road toward Port Ansel.
- **Old code preserved safely:** `main` (Dec 23) and `wip/roguelike-test` (Dec 27) remain untouched on GitHub as archives.

---

## 1. Clone, Build, and Open in UE 5.9

```powershell
git clone https://github.com/slotsandclots/whiteout-road.git
cd whiteout-road
git checkout v2/vertical-slice
.\CopyData.bat
.\Build.bat
```

Then double-click `WhiteoutRoad\WhiteoutRoad.uproject` to open it in **Unreal Engine 5.9**.

What is already enabled in `WhiteoutRoad.uproject`, `WhiteoutRoad.Build.cs`, and `DefaultEngine.ini`:
- **Plugins:** `ChaosVehiclesPlugin`, `EnhancedInput`, `Niagara`, `IKRig`, `HairStrands`, `RigLogic`, `ProceduralVegetationEditor`.
- **Rendering:** Software **Lumen GI & Reflections**, Mesh Distance Fields, Virtual Shadow Maps, Volumetric Fog, Nanite, Auto Exposure, and a **60 FPS default cap** (`t.MaxFPS=60` + `AWRVerticalSliceGameMode::DefaultMaxFPS`).
- **Salvaged core:** Deterministic rules/Hold engine (`WRGame`, `WRGameHold`, `WRProfile`, `WRJson`, `WRLines`), ~110 CC0 audio WAVs (`WhiteoutRoad/Content/Audio/Sfx/`), and core companion writing (`data/companions.json`).

---

## 2. Recommended Free Assets to Add in Unreal Editor (Fab / Mixamo)

No custom Blender scripts required for the vertical slice:

1. **Drivable Vehicle (Chaos Vehicles):**
   - Start from UE5's built-in **Vehicle Template** (Add > Add Feature or Content Pack > Vehicle) for an instant working Chaos Vehicle rig/wheel Blueprints, then swap in a Minivan/SUV mesh from Fab (e.g., Epic's free *City Sample Vehicles* `vehicle02_Car` or a drivable vehicle pack with interior cabin).
2. **Real Mocap Animations (No procedural bone math!):**
   - **Epic Game Animation Sample** (free on Fab) — 500+ motion-captured animations + Motion Matching / IK Rig setup.
   - **Mixamo** (free) — grab 6–8 seated/cabin clips: *Sitting Idle*, *Sitting Talking*, *Sitting Rubbing Arms / Cold*, *Sitting Nervous / Looking Around*, *Bracing / Impact*, *Walking Slow*.
   - Use UE 5.9 **IK Retargeter** (`IKRig` plugin is already enabled) to retarget them cleanly onto your MetaHuman / UE5 Mannequin skeletons.
3. **Characters:**
   - Create or customize the 6 core companions (**Walt, Mara, Dale, Irene, Toby, Vivian**) with **MetaHuman Creator** (inside UE 5.9) or Fab winter-clothed characters, using real UE5 AnimBlueprints + Chaos Cloth.
4. **Snowy Mountain Road Environment:**
   - **Fab Megascans (free):** Fresh Snow surface, Asphalt/Snowy Road surface, Granite Rocks, Guardrail, Firewood.
   - **Pines:** UE 5.9's built-in `ProceduralVegetationEditor` conifer assets (already enabled).
   - **Blizzard:** A **Niagara** GPU snow particle system attached near the vehicle/camera (works in both Editor and packaged Shipping builds).

---

## 3. Building the Vertical Slice in Unreal Editor (4 Steps)

### Step A — Create the Snowy Road Level (`Content/Maps/L_WhiteoutSlice`)
1. Create a new level (**File > New Level > Basic** or **Open World**), save as `Content/Maps/L_WhiteoutSlice`.
2. Add real UE5 atmosphere & lighting:
   - `DirectionalLight` (Atmosphere Sun Light, cool winter overcast tint)
   - `SkyAtmosphere` + `SkyLight` (**Real Time Capture = On**)
   - `ExponentialHeightFog` (**Volumetric Fog = On**, low scattering albedo for thick whiteout haze, headlight cones will cut straight through it!)
   - `PostProcessVolume` (Unbound, subtle cold color grade, auto-exposure min/max clamped so snow doesn't blow out)
3. Sculpt a **1.5–2 km winding mountain road** using **Landscape + Landscape Splines** with three clear landmarks:
   - **Start (0 m):** Bus wreck clearing (Crash Intro + Boarding Choice).
   - **Mid-road (~900 m):** Roadside Encounter pullover (stranded car / flare / silhouette in headlights).
   - **End (~1,800 m):** Sheltered Night 1 camp clearing (off-road turnout with trees).
4. Once saved, point `WhiteoutRoad/Config/DefaultEngine.ini` `GameDefaultMap` and `EditorStartupMap` to `/Game/Maps/L_WhiteoutSlice.L_WhiteoutSlice`.

### Step B — Wire Your Hero Minivan (`BP_Minivan` → `AWRRoadVehicle`)
1. Create a Blueprint Class inheriting from **`AWRRoadVehicle`** (`Content/Blueprints/BP_Minivan`).
2. Assign your vehicle Skeletal Mesh, AnimBlueprint (wheel rotation/steering), and Chaos Vehicle Wheel Blueprints (set lower tire friction multipliers on snow/ice — around `0.55–0.75` for weighty winter drift).
3. Position `DriverCamera`, `HeadlightLeft`, `HeadlightRight`, and `CabinDomeLight` on your mesh in the Viewport.
4. Create an Enhanced Input Mapping Context (`IMC_Driving`) and Input Actions (`IA_Throttle`, `IA_Brake`, `IA_Steer`, `IA_Handbrake`, `IA_Look`, `IA_Headlights`, `IA_Wipers`, `IA_Heater`, `IA_Defroster`, `IA_Radio`, `IA_ToggleCamera`) and slot them into the **`Whiteout | Input`** category on `BP_Minivan`.
5. Hook up diegetic cabin feedback in `BP_Minivan`'s Event Graph:
   - **Windshield Frost / Snow:** Feed `GetWindshieldObscuration()` (or `WindshieldFrost` + `WindshieldSnow`) into a Dynamic Material Instance on the windshield glass.
   - **Wipers:** Rotate wiper meshes using `WiperPhase` (0..1) and bind **`OnWiperSweep`** to play `Content/Audio/Sfx/wipe1..4.wav`.
   - **Dashboard Gauges:** Drive Fuel needle from `GetFuelNormalized()`, Speedometer from `SpeedKmh`, Temp gauge from `CabinTemperatureC`, warning light from `EngineHealth`.
   - **Cabin Audio:** Bind **`OnCabinSystemToggled`** (heater fan, radio static/broadcasts, door opening letting blizzard wind roar in) and **`OnCollisionImpact`** (`crash.wav`).

### Step C — Wire Seated Companions (`BP_Passenger` + `UWRPassengerComponent`)
1. Create `BP_Passenger` (your MetaHuman/character Blueprint) and add **`UWRPassengerComponent`**.
2. Attach 4 child instances (or ChildActorComponents) inside `BP_Minivan` at the 4 passenger seats with `SeatIndex = 0, 1, 2, 3`.
3. In your character's **AnimBlueprint**, read `UWRPassengerComponent` each update and drive real mocap blends:
   - Base pose: retargeted seated idle mocap.
   - **Additive Shiver layer:** blend weight = `ShiverAlpha` (note: automatically drops to `0` when `Hold <= 1` — a subtle sign that someone stopped feeling the cold!).
   - **Additive Brace / Flinch:** blend weight = `BraceAlpha` (fires automatically on hard braking / collisions!).
   - **Inertial Lean BlendSpace (2D):** `LeanSide` (-1..1) and `LeanForward` (-1..1).
   - **Head / Eye Aim Offset:** weight = `LookAtDriverAlpha` when `bIsTalking` is true.
   - Bind **`OnSubtleSign`** (`Shivering`, `SoftHumming`, `NoCold`, `DoorReach`) to play subtle spatial audio (`hum_man.wav` / `hum_woman.wav` / `hum_young.wav`) or facial expressions.

### Step D — Wire Sequencer Cutscenes & Road Encounters
1. Create `BP_VerticalSliceGameMode` inheriting from **`AWRVerticalSliceGameMode`**, set `DefaultPawnClass = BP_Minivan`, and override **`BP_OnSlicePhaseChanged`** to show your UMG choice screens (e.g., `BoardingChoice` calls `UWRCrewSubsystem::BoardCompanion` / `LeaveCompanionBehind`).
2. Author your 3 vertical-slice cutscenes in **Unreal Sequencer** (`LevelSequence` assets with real mocap + Cine Cameras + MetaHuman facial animation):
   - `LS_CrashIntro` (Bus crash aftermath → hands off to Boarding Choice)
   - `LS_RoadsideEncounter` (Triggered mid-road when you stop or pass)
   - `LS_Night1Camp` (Night pullover, heater/fire vs. fuel choice, subtle Hold slip)
3. Drag **`AWREncounterTrigger`** actors onto your spline road in `L_WhiteoutSlice`, assign `EncounterId`, `PlacedSequenceActor` (or `SequenceToPlay`), `bAutoStopVehicle`, and optional `RequiredStoryFlag` / `BlockedByStoryFlag`.

---

## 4. Salvaged CC0 Audio Ready to Use (`WhiteoutRoad/Content/Audio/Sfx/`)

All ~110 CC0 WAVs from the previous build are preserved in `WhiteoutRoad/Content/Audio/Sfx/`. Useful highlights for the vertical slice:
- **Vehicle & Driving:** `idle.wav`, `drive.wav`, `skid.wav`, `crash.wav`, `crash_bus.wav`, `horn.wav`, `belt.wav`, `door.wav`, `wipe1.wav`–`wipe4.wav`, `wind_car.wav`
- **Blizzard & Outdoor:** `wind1.wav`–`wind3.wav`, `a_snowfall.wav`, `frost.wav`, `step1.wav`–`step4.wav`, `fire.wav`
- **Subtle Supernatural & Radio:** `radio.wav`, `radio_tune.wav`, `static.wav`, `hum_man.wav`, `hum_woman.wav`, `hum_young.wav`, `hum_door.wav`, `wind_call.wav`, `call_far.wav`
- **Mood Stings:** `m_road.wav`, `m_seats.wav`, `m_warm.wav`, `m_tense.wav`, `m_walkoff.wav`, `m_still.wav`

*(Original uncut CC0 recordings remain archived on branch `recordings-files`.)*
