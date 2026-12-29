# Whiteout Road (v2 — Vertical Slice)

A solo **winter road-trip survival drama** (*Pacific Drive* meets *Until Dawn*) built in **Unreal Engine 5.9**.

An evacuation bus crashes in a coastal blizzard. You salvage a minivan with too few seats for everyone, drive through whiteout mountain roads keeping your vehicle and passengers alive (fuel, cabin warmth, visibility, wipers, defroster, injuries, rations, trust), and navigate a subtle, slow-burn supernatural unease as the storm closes in on Port Ansel.

---

## Start Here

- **AI Agents:** Read [`AGENTS.md`](AGENTS.md) / [`CLAUDE.md`](CLAUDE.md) first. This branch uses **real UE 5.9 systems** (Chaos Vehicles, AnimBlueprints + real mocap, Sequencer, Lumen, Volumetric Fog, Niagara, `.umap` levels) — never C++ box worlds or hand-coded bone math.
- **Unreal Editor Setup:** Follow [`docs/V2_EDITOR_SETUP.md`](docs/V2_EDITOR_SETUP.md) to clone, build, add free Fab/Mixamo assets, and wire up the vertical slice in UE 5.9.

## Quick Build (Windows, Unreal Engine 5.9)

```powershell
git clone https://github.com/slotsandclots/whiteout-road.git
cd whiteout-road
git checkout v2/vertical-slice
.\CopyData.bat
.\Build.bat
```

Then open `WhiteoutRoad\WhiteoutRoad.uproject` in Unreal Engine 5.9.

## Repository Layout

| Path | What it is |
| --- | --- |
| `AGENTS.md`, `CLAUDE.md` | Non-negotiable UE 5.9 workflow & scope guardrails for AI agents |
| `docs/V2_EDITOR_SETUP.md` | Step-by-step Unreal Editor vertical slice assembly guide |
| `WhiteoutRoad/Source/WhiteoutRoad/` | Blueprint-first C++ gameplay core (`AWRRoadVehicle`, `UWRCrewSubsystem`, `UWRPassengerComponent`, `AWRCinematicDirector`, `AWREncounterTrigger`, `AWRVerticalSliceGameMode`) + salvaged rules/audio modules (`WRGame`, `WRGameHold`, `WRProfile`, `WRAudio`) |
| `WhiteoutRoad/Content/Audio/Sfx/` | ~110 salvaged CC0 SFX, storm, vehicle, and humming WAVs |
| `data/` | Companion writing, event data, and rules JSONs (synced to `WhiteoutRoad/Content/Data/` via `CopyData.bat`) |
| `reference/` | Deterministic JS rules engine and data validators (`validate.js`, `validate_events.js`) |

## Archive Branches

- `main` (Dec 23) and `wip/roguelike-test` (Dec 27) preserve the earlier all-C++ prototype untouched.
- Store branches (`recordings-files`, `voice-tool`, `previews`, `room-files`, `vehicle-files`, `checkpoint-files`, `handover-files`) are read-only asset archives — never merge them.
