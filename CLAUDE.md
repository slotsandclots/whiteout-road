# CLAUDE.md — Whiteout Road v2 (Unreal Engine 5.9)

**STOP AND READ `AGENTS.md` BEFORE DOING ANYTHING.**

Summary of mandatory rules for every Claude session on this branch (`v2/vertical-slice`):

1. **This is NOT an all-C++ project.** Real Unreal Engine 5.9 workflows are mandatory: **Chaos Vehicles**, **Enhanced Input**, **AnimBlueprints + real mocap + IK Retargeter**, **Sequencer (`LevelSequence`)**, **UMG**, **Lumen GI**, **Volumetric Fog**, **Niagara**, and **real `.umap` Editor levels**.
2. **NEVER hand-code animations** (no C++ bone rotations, no sine-wave poses, no Python `moves*.json` keyframes).
3. **NEVER build 3D levels, buildings, rooms, vehicles, or props in C++ or headless Python `bpy` scripts.**
4. **NEVER fake cutscenes or camera cuts in C++.** Use Unreal Sequencer (`AWRCinematicDirector`).
5. **NEVER bring back FPS box-room floor-pickup scavenging.** The core playable loop is **hands-on winter driving + tactile car cabin survival** (*Pacific Drive* meets *Until Dawn*) with a **subtle** supernatural undercurrent.
6. **If a task belongs in the Unreal Editor** and you do not have a live Unreal Editor MCP/tool connected, **give concise step-by-step Editor instructions instead of writing C++ workarounds.**
7. **Before writing code for any feature**, state what belongs in **C++** vs. **Unreal Editor / Blueprint / Assets** and confirm scope stays inside the **15-minute vertical slice** (The Wreck → Minivan drive → 1 Roadside Encounter → Night 1 Camp, core 6 companions).
8. **Run `python3 tools/check/names.py`** after any C++ changes to prevent MSVC C4458 shadowing errors, and **never commit Fab/Epic/MetaHuman binaries** to this public repo.

Full architecture and rules: see [`AGENTS.md`](AGENTS.md) and [`docs/V2_EDITOR_SETUP.md`](docs/V2_EDITOR_SETUP.md).
