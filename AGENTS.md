# Whiteout Road v2 — AI Agent Rules (READ FIRST)

This repository branch (`v2/vertical-slice`) is an **Unreal Engine 5.9** project built with **real Unreal Engine workflows** — NOT an all-C++ procedural prototype.

Every AI agent working in this repository **MUST** obey these rules before proposing or writing any code.

---

## 1. Non-Negotiable Guardrails

1. **NEVER hand-code character animations or poses.**
   - Do **not** write C++ bone rotation math, sine-wave passenger animations, or Python-generated JSON keyframe files (`moves*.json`).
   - All character motion MUST use real Unreal Engine 5.9 animation tools: **real mocap clips** (Epic *Game Animation Sample*, Mixamo, Fab), **IK Retargeter**, **AnimBlueprints**, **Blend Spaces**, **Aim Offsets**, **Control Rig**, and **Chaos Cloth**.
   - C++ may only expose clean gameplay float/bool drivers (see `UWRPassengerComponent`) for an AnimBlueprint to consume.

2. **NEVER build 3D levels, rooms, buildings, vehicles, or props in C++ or headless Python `bpy` scripts.**
   - Do **not** spawn `StaticMeshComponent` cube/box rooms, C++ procedural houses, or headless Blender geometry scripts.
   - All environments, props, lighting, and weather MUST be authored in **Unreal Editor** using `.umap` levels, **Landscape + Spline Roads**, **Fab / Megascans**, **MetaHumans**, **Lumen GI & Reflections**, **Volumetric Fog**, and **Niagara**.

3. **NEVER fake cutscenes or camera timelines in C++.**
   - All cinematic scenes MUST be built in **Unreal Sequencer (`LevelSequence`)** with **Cine Cameras**, real mocap, and facial animation — triggered cleanly via `AWRCinematicDirector` / `AWREncounterTrigger`.

4. **NEVER rebuild the scrapped FPS box-room scavenging loop.**
   - The core hands-on playable loop is **winter driving + tactile car cabin survival** (*Pacific Drive* meets *Until Dawn*) using **Chaos Vehicles (`AWRRoadVehicle`)** and **Enhanced Input**, plus choice-driven roadside stops and Night 1 camp survival.

5. **When a task belongs in Unreal Editor, DO NOT fake it in C++.**
   - If you have a connected Unreal Editor tool (e.g., UE5 MCP), use it to wire real UE assets/Blueprints/Levels — never procedural C++ hacks.
   - If you do NOT have live Editor access, **stop and give concise step-by-step Editor instructions** (and only write the small Blueprint-exposed C++ hooks that the Editor asset needs).

6. **Always state the UE5 Ownership Split before implementing any feature.**
   - Before writing code, briefly list:
     - **C++ owns:** state, simulation, data loading, Blueprint-exposed properties/delegates.
     - **Unreal Editor / Blueprint / Assets own:** meshes, maps, materials, AnimBPs, mocap, Sequencer, UMG layout, Niagara, MetaSounds.

---

## 2. Locked-In Premise & Vertical Slice Scope

- **Premise:** Winter road-trip survival drama (*Pacific Drive* meets *Until Dawn*). Real human survival (cold, fuel, visibility, injuries, rations, who gets a seat) is the core. The supernatural element (**Hold** / subtle entrancement / storm unease) stays **subtle, ambiguous, and slow-burn**.
- **Scope Lock (Vertical Slice Only):**
  - **1 Opening:** The Wreck (evacuation bus crash → boarding choice).
  - **1 Hero Vehicle:** Minivan (`AWRRoadVehicle` → `BP_Minivan`, 4 passenger seats).
  - **Core 6 Companions:** Walt, Mara, Dale, Irene, Toby, Vivian (`data/companions.json` → `UWRCrewSubsystem`).
  - **1 Playable Route:** Day 1 drive → 1 Roadside Encounter → Night 1 Camp (`L_WhiteoutSlice`).
  - Do **not** expand scope to extra openings, extra survivors, extra endings, or multi-day sprawl unless the user explicitly asks.

---

## 3. Code & Repo Safety Rules

- **Public repository / Licensing:** Never commit Epic/Fab/MetaHuman/City Sample binary assets (`.uasset`, `.fbx`, `.blend`, textures of derived characters) to git. Keep them in gitignored folders.
- **No MSVC C4458 shadowing:** Local variables and function parameters must not shadow class member names. Run `python3 tools/check/names.py` after any C++ edit.
- **Keep a default frame cap (60 FPS):** Do not remove `t.MaxFPS=60` / `AWRVerticalSliceGameMode::DefaultMaxFPS` without user approval.
- **Never `git add -A`:** Stage files explicitly by path.
- **Historical archives:** `main` and `wip/roguelike-test` hold the older all-C++ prototype archive; never merge them back into `v2/vertical-slice`.

---

## 4. Key Architecture Files (Start Here)

- `docs/V2_EDITOR_SETUP.md` — Unreal Editor 5.9 vertical slice setup guide
- `WhiteoutRoad/Source/WhiteoutRoad/WRRoadVehicle.h/.cpp` — Chaos Vehicle + winter cabin survival base class
- `WhiteoutRoad/Source/WhiteoutRoad/WRCrewSubsystem.h/.cpp` — Core 6 companions, seats, supplies, trust, subtle Hold cues
- `WhiteoutRoad/Source/WhiteoutRoad/WRPassengerComponent.h/.cpp` — AnimBlueprint data bridge for seated passengers
- `WhiteoutRoad/Source/WhiteoutRoad/WRCinematicDirector.h/.cpp` — Unreal Sequencer runtime wrapper
- `WhiteoutRoad/Source/WhiteoutRoad/WREncounterTrigger.h/.cpp` — Spline road encounter trigger
- `WhiteoutRoad/Source/WhiteoutRoad/WRVerticalSliceGameMode.h/.cpp` — Vertical slice phase manager & 60 FPS cap
- `WhiteoutRoad/Content/Audio/Sfx/` — ~110 salvaged CC0 sound effects, storm, vehicle, and humming WAVs
