# Handover: what only the PC knows

Written Dec 22 2026, 16:30 PST, by the session that did the work on the PC. Measured or run on that day unless it says otherwise. Checkout: `F:\Whiteout Road`, code and data at `wip/second-build` 5690683.

Words used here: **built** = compiled in Unreal. **checked** = `Check.bat` passed. **run** = seen working by itself once. **seen** = I looked at pictures of it. **approved** = Noble said so.

## 1. State on the PC

| What | State |
| --- | --- |
| Game code, 5690683 | built 12:09 PST at the first attempt, no errors; one warning: `WRStorm.cpp(308)`, `bUsedWithSkeletalMesh` is deprecated in 5.9 |
| Rules, all six openings | checked with this build, 12:23 PST: PASS and MATCH six times |
| Crash film 0 to 28 s | filmed with 847078b (`previews`, `wreck_drive_4`), seen. Noble: "Crash is okay", but the shout "Hold on, everybody" is too mechanical |
| New shouts | recorded (`voice-tool`, folder `shout`), not chosen, not in the game. By the tool's own measure only 1 to 3 of 13 lines per take are good |
| New storm (`WRStorm.cpp`) | built; the people and bridge pictures were taken with this code. The storm sheet `tools/storm/sheet.txt` has never been run |
| Player's coat | imported 12:19 PST, seen in camp pictures (`in-game-4`) |
| Last bridge | run once each with minivan `jump` and snowplow `stay` (`bridge-1`), 21 of the 62 pictures of that session looked at |
| Snow in the Hospital corridor | imported 16:38 PST, 0 faults; the corridor itself not looked at since |
| Seven endings, vehicles, storm sheet, second half of the wreck film, five intros with the new people | no pictures with this build |
| Repaired `-WRPopCheck` | built, never run |

### The last versions of the evening

| Version | Built | Checked | Run | Seen |
| --- | --- | --- | --- | --- |
| 101ce23 | 16:34 PST, no errors | PASS and MATCH six times | Wreck opening, first play screen, road, camp, stop on foot, morning; ended normally, storm shaders good | 14 pictures (`previews`, `final-1`). Walt kneeling at camp has his head again |
| 343f795 (adds 25 acted stops) | 16:45 PST, no errors | PASS and MATCH six times | `s_mail` (read) and `s_honesty` (pay); the start screen through `Play.bat` with `-WRMenu` | 27 pictures (`previews`, `final-stops`). **The other 23 stops, and the other answers of these two, have never been run** |

Both print two harmless warnings (`WRStorm.cpp` 175 and 321). The models of the own hospital corridor, funeral church and church hall (43, 39, 59) and of `SnowTrees` and `SnowShapes` are **not imported on this PC**: the log says so and the plain look stands in.

Weak spots seen in the two stops: in both, the player keeps their arms folded while they pay or while others read; the page and sign writing is only dark bars; the jars are plain coloured cylinders; the opening of the mailboxes shows one person at the very edge of the picture.

No blue screen, no display driver reset, no machine check since the restart at 10:25:33 PST. No process of ours is running.

## 2. Folders that are not in git

Sizes on disk. "Needed" = the game in its realistic look needs it. Without the art packs the game still starts and falls back to simple shapes.

### In `WhiteoutRoad\Content` (about 15 GB; of it only `Audio` and `Data` are in git)

| Folder | Size | What, from where | Make again | Needed |
| --- | --- | --- | --- | --- |
| `CitySampleVehicles` | 7.5 GB | Fab pack City Sample Vehicles, Epic Games. Bus, cars, lorry | add to the project from Fab (Noble must be signed in) | yes |
| `CitySampleCrowd` | 6.1 GB | Fab pack City Sample Crowds, Epic Games. Bodies, faces, clothes, luggage; MetaHuman-type rigs | same | yes, every person rests on it |
| `Characters` | 678 MB | our own people: Dale 124, Mara 117, Toby 114, Irene 103, Vivian 102, Walt 80, Player 39 MB. Made in Blender from City Sample bodies | import again from `_blender\import` | yes; without them the plain look stands in |
| `Vehicles` | 184 MB | our own Blender models: Plow, ArmyTruck, Snowcat, Hearse, Ambulance, Tent, Checkpoint, CbRadio, WreckBits | import again; ArmyTruck and Checkpoint from branch `checkpoint-files`, the rest from `_blender\import` | yes |
| `TileableForestRoad` | 74 MB | Fab pack Tileable Forest Road, Serkan CINAR, **CC BY: a released game must name the author** | from Fab | yes |
| `Fab` | 38 MB | free Megascans, low tier: firewood, granite rock, metal guardrail, snowy rock pile, fresh snow surface | from Fab | yes |
| `Own` | 33 MB | our own rooms: Diner, Intro_props, Shared (materials, textures, lake ice `M_Ice`) | branch `room-files` plus `import_room.py`; ice: `make_ice.py` | yes |
| `Outfits` | 123 MB | free clothes from Fab: SurvivorOutfit, ChulloHat, and `Fitted` (Walt's first coat). Their publishers are not noted anywhere in the project; look them up in the Fab library before a release | from Fab, `Fitted` not | no: nothing in `data` or the code names `/Game/Outfits` |

The pines come from the engine plugin Procedural Vegetation Editor (`ConiferTree_...`), not from a pack. There is no `Content\MetaHumans` folder.

### Next to the game

| Folder | Size | What | Make again | Needed |
| --- | --- | --- | --- | --- |
| `_blender\import` | 505 MB | FBX and PNG as they go into Unreal: six people and the player (loose files), folders `ambulance cb_radio hearse intro_snow snowcat snowplow tent wreck_bits` | from the scripts in `tools/characters`, `tools/vehicles`, `tools/rooms`; for the people hours of work. **Treat as the only copy** | no, only to import |
| `_blender\export` | 144 MB | the City Sample bodies, faces, clothes and textures exported from Unreal, the starting point in Blender | export again from the pack in Unreal | no |
| `_voices` | 16 GB | Qwen3-TTS: `models` 8.5 GB (VoiceDesign and Base, 1.7B), `env` 6.9 GB (Python), `python`, `uv`, `refs` 18 MB (reference voices), `picks`, scripts and line lists | `install-qwen.ps1` downloads about 12 GB; `refs`, `picks` and lists are on branch `voice-tool` | no, only to make voices |
| `tools\tts` | 215 MB | sherpa-onnx and the Kokoro model, the first voices; `radio_clean`: unprocessed radio lines | `THIRD_PARTY.md` | no |
| `_integration` | 2.7 GB | an old second checkout (git worktree at 33d1045), nothing unsaved | everything in it is on origin | no |
| `WhiteoutRoad\DerivedDataCache` | 5.7 GB | Unreal's cache | fills itself; the first start then takes long | no |
| `WhiteoutRoad\Intermediate`, `Binaries` | 2.8 GB, 91 MB | build products | `Build.bat` | `Binaries` yes |
| `WhiteoutRoad\Saved` | 2.8 GB | almost all of it `Screenshots`: 2209 test pictures of Dec 21 and 22, of which `WindowsEditor` (1.2 GB) are single film frames; also logs, one crash report. **There is no saved game yet**: the game writes `Saved\SaveGames\WhiteoutRoad.json` only when a run ends, and that folder has never been there. Once it exists it is Noble's: never touch it, never test in it | the pictures no | no |
| `WhiteoutRoad\Saved_e2` | 798 MB | single frames of an older test of the drive | film again | no |
| `WhiteoutRoad\Saved__imp` | 13 MB | the import runs' own Saved folder | by itself | no |

There is no `_recordings` folder any more: the 19 recordings are on branch `recordings-files`, compared by hash before the local copy went. Five more (`list-2.json` on `wip/recordings-2`) were **not** downloaded.

Outside the project: Unreal's shared cache (`%LOCALAPPDATA%\UnrealEngine\Common\Zen`, 12 GB, shared with every Unreal project on the PC).

**Never publish or commit:** anything made from Epic's City Sample (people's FBX files, `_blender`, `Content\Characters`), the packs, the Fab clothes. Licence: Unreal projects only.

### Branches that are stores, not code

`previews` (films and pictures, 296 MB), `voice-tool` (voice takes and tool, 352 MB), `room-files` (43 MB), `checkpoint-files` (49 MB), `recordings-files` (73 MB). Never merge them.

Local branches `local/big` and `local/big2` hold one and three merge commits that are not on origin. They are superseded by `wip/second-build`; left as they are. No stashes, no uncommitted changes.

## 3. Versions

| What | Version | Where |
| --- | --- | --- |
| Unreal Engine | 5.9.0, changelist 61469031, release branch | `C:\Users\P\Epic Games\UE_5.9` |
| Visual Studio | 2022 Build Tools 17.14.47, MSVC toolchain 14.44.35230 (folder 14.44.35207), Windows SDK 10.0.26100.0 | `C:\Program Files (x86)\Microsoft Visual Studio\2022\BuildTools` |
| .NET for the build | 10.0, comes with Unreal | |
| Blender | 5.2.6 LTS | `C:\Program Files\Blender Foundation\Blender 5.2` |
| Node.js | 26.13.1 | `C:\Program Files\nodejs` |
| Git | 2.56.0 | with Git Bash, which the scripts below need |
| Python | no Python installed for general use. Only 3.12.16 inside `_voices\env` | |
| Voice environment | qwen-tts 0.1.1, torch 2.8.0+cu126, transformers 4.57.3, accelerate 1.12.0, librosa 1.0.1, soundfile 0.14.0 | `_voices\env` |
| Windows | 11 Home 26H2, build 26300.10251 | |
| Graphics card | RTX 4090, driver 617.42, power limit 315 W (set by Noble, also undervolted) | |
| Processor, memory | Ryzen 7 5800X3D (8 cores, 16 threads), 32 GB | |
| Free space | F: 621 GB of 932, C: 1.6 TB of 1.9 | |

The scripts in `tools/characters`, `tools/vehicles` and `tools/rooms` ran in the cloud with `pip install bpy ...`, not in the Blender on this PC.

## 4. Rules for this PC

On Dec 22 about 10:24 PST the PC had a blue screen (0x133, DPC watchdog) while the voice tool and an Unreal build ran at the same time. The cause is not known; the undervolted graphics card is the strongest suspect. Since then:

- **One heavy job at a time**: Unreal build, game or editor, Blender, voice tool. A minute's break between them. Builds on 8 of 16 threads, the game at 30 frames.
- Before each job look for a new blue screen or driver reset (`bad.ps1`). If there is one: start nothing, tell Noble.
- Leave Windows, drivers and the settings of the graphics card alone.
- Other projects on this PC are not ours. Their Blender started in short bursts all day; wait for a gap, never close it.
- Close only what you started, by process id. Never stop programs by name.
- Test with `-WRSave=<temp file>`, never with Noble's save.

### Readings of the last session (Dec 22, PST, highest values; memory = least free)

| Ended | Job | Card | Card memory | Power | Free memory |
| --- | --- | --- | --- | --- | --- |
| 11:11 | wreck voices | 53 C | 15.7 GB | 150 W | 6.8 GB |
| 11:31 | import of six people | 43 C | 5.1 GB | 70 W | 2.9 GB |
| 11:45 | Toby's voices | 52 C | 17.2 GB | 109 W | 11.3 GB |
| 11:54 | crash film, 720p | 45 C | 6.9 GB | 53 W | 5.0 GB |
| 12:07 | voice test | 51 C | 8.1 GB | 132 W | 10.7 GB |
| 12:08 | full build | 43 C | 1.9 GB | 37 W | 18.2 GB |
| 12:15 | shouts | 48 C | 12.0 GB | 98 W | 10.8 GB |
| 12:19 | import of the player | 49 C | 4.2 GB | 121 W | 3.8 GB |
| 12:23 | Check.bat | 42 C | 2.0 GB | 36 W | 18.6 GB |
| 12:26 | people, 20 pictures, 1080p | 49 C | 9.6 GB | 124 W | 2.6 GB |
| 12:30 | last bridge, 42 pictures, 1080p | **67 C** | 10.3 GB | **315 W** | **0.8 GB** |

The last line is not the game alone: the card still drew 314 W after the game had closed, so something else was using it. The free memory is what Windows calls free, without its cache.

## 5. The commands as they were really run

The scripts are in `tools/pc` and are meant for Git Bash. They write to a work folder, `WR_WORK`, by default `~/whiteout-work` (**no spaces in that path**). They were moved there from a temporary folder on Dec 22 and lost their fixed paths in doing so: after that only `heavy.sh` was started again; the others passed a syntax check only. The originals did all the work above. Since then `run.sh` and `prevdir.sh` have also really been run from there.

    cd "/f/Whiteout Road/tools/pc"

| Job | Command |
| --- | --- |
| Any heavy job | `bash heavy.sh <name> <command ...>`: looks for a crash, waits for other programs, breaks, logs heat and memory |
| Build, half the threads | `bash heavy.sh build bash build.sh` (first `CopyData.bat` if `data` changed). About a minute. `Build.bat` does the same on all threads |
| Copy data | `CopyData.bat`. `data\*.json` is the source; the game reads `Content\Data` |
| Check the rules | `bash heavy.sh check "/f/Whiteout Road/Check.bat" </dev/null`. Two and a half minutes; must say PASS and MATCH six times |
| Play | `Play.bat`; `Play.bat -WRLowPoly` for the simple look |
| Picture sheet | `bash heavy.sh ppl bash run.sh ppl <folder> 220`: plays `tours/ppl.txt`, writes named JPEGs and `log.txt` to `$WR_WORK/out/<folder>`, says which are missing or nearly black |
| Pictures online | `bash prevdir.sh "message" $WR_WORK/out/<folder>`: the folder onto `previews`, the checkout untouched |
| Film, 24 fps, with sound | `bash heavy.sh film bash recp.sh e3 0 28.5 24 1280 720`: name, from, to (seconds), frames, size. Single frames in `Saved_e3\Screenshots\WindowsEditor`, sound in `$WR_WORK/track_e3.wav` |
| Join to mp4 | `powershell -NoProfile -ExecutionPolicy Bypass -File mp4.ps1 <frames folder> <wav> <out.mp4> 2 <last> 24 5000000`, Windows paths. No ffmpeg on this PC: it uses Windows' own encoder. The last frame is the number of files minus 1 |
| Look at a film | `fsheet.ps1` (many frames on one sheet), `cuts.ps1` (single frames round a cut), `stills.ps1` |
| People popping or jumping | `-WRPopCheck`, already in `recp.sh`. Read `PopCheck` in the log |
| Imports | write the wanted lines into `tools/pc/import.py`, then `bash heavy.sh import bash import.sh` |
| Voices | `bash heavy.sh v bash voices.sh <list>`: `_voices/<list>.json` to `_voices/<list>`, 8 takes; stops by itself above 80 C or below 2 GB free memory. Then `pushvoices.sh <list> "message"` |

Lines for `import.py`:

    for w in ('walt','dale','toby','mara','irene','vivian','player'): run(R+'characters/import_%s.py'%w,[],w)
    run(R+'vehicles/import_vehicle.py',['cb_radio','wreck_bits'],'props')
    run(R+'rooms/import_room.py',['diner'],'diner')

Useful switches of the game: `-RenderOffscreen` (without it a covered window runs at 8 frames), `-saveddirsuffix=<name>` (own Saved folder), `-WRSeed=7`, `-WRSeqFrom`, `-WRQuitAt`, `-WRScript`, `-WRSave`, `-WRSoundTrack`, `-WRFilm`. Costs per pass: `EXTRA="-csvGpuStats -csvCaptureFrames=4000"` before `bash heavy.sh ... run.sh` leaves a CSV beside the pictures (prepared, never run).

**Any switch beginning with `-WR` turns the start screen off.** To test it, add `-WRMenu`.

**The game has no frame limit of its own.** Started with `Play.bat` it runs as fast as the card can: the start screen reached about 108 frames a second, 311 W and 61 C within half a minute (Dec 22, 17:00 PST). `-dpcvars=t.MaxFPS=30` did not hold it back; `"-ExecCmds=t.MaxFPS 30"`, as in `snap.sh`, does.

Steps of a picture script: `opening <id> [x|now]`, `go night|road|morning|gate|stop:<id>|scavenge:<id>`, `event <id>`, `choose <id>`, `skip`, `car <id>`, `join <id>`, `leave <id>`, `weather <id>`, `tune <slider> <value> <n>`, `undo <slider>`, `shot <name>`, `state`, `quit`. `mk3.js` and `mk4.js` made the tours; the ones ready but not run with this build: `tve` (vehicles), `tend` (endings), `tev` (events), `tka` to `tkf`, `stm` (storm).

## 6. What goes wrong, and what helped

- **`import_room.py intro_snow` stopped with `KeyError: 'T_Plain_D'`** (solved). The script takes `T_Plain_*` only from the folder being imported, and `intro_snow` did not bring it. Copying `T_Plain_D.jpg`, `T_Plain_N.png`, `T_Plain_ORM.jpg` from `room-files:intro_props/` into `_blender\import\intro_snow` cured it. On branch `room-files` the folder `intro_snow` now has them too.
- **Winch hut of the last bridge**: the light inside is so strong that coat and hair look bleached (`bridge-1`, `van_jump_2s`). Not touched.
- **Dark bridge pictures**: 13 of 42 were reported as nearly black (`van_9.5s`, `van_12.0s`, `van_jump_4s`, `10s` to `28s`). I looked at all 13: none is empty, they are night pictures with little light, and the message only means that nothing in them is bright. Two faults showed up in them. At `van_9.5s` and `van_12.0s` rows of lit windows hang in the blue air, with nothing to be seen of what they belong to. At `van_jump_4s` the driver's head and hair stick out through the roof of the minivan.
- **A check can be blind.** PopCheck reported "0 faults, biggest step 0.0 cm" for the drive because it never followed the people in the seats. So "0 faults" in the films before 5690683 means nothing for the drive. It now says how many people it watched: if that is 0, it saw nothing.
- **A build log that is old.** Once a success was read from the log of the build before. Delete the log first or check its time.
- **Building while the game or editor is open** fails: the DLL is locked. Close ours first.
- **Git merge during an import** fails half way ("unable to unlink"): Unreal holds the Python files open. Merge only when no import runs.
- **Imports ending without an error can still have failed**: search the log for `FAILED`, `import failed`, `no material for`, and for `0 faults` with rooms.
- **`Art: our own '...' is not on this machine`** in the log: something is not imported; the plain look stands in.
- **Bus wipers** are welded into the pack's bus and cannot move. **Toby's face**: smooth like a doll's, the hair sits like a cap, he looks about ten instead of fifteen (seen in `wreck_drive_4`).
- **Changing fog and smoke smears** because Unreal blends it over several frames; emissive in a volume material is not multiplied by its density, do that in the material.
- **Reading paths in Git Bash**: `/tmp` and `/c/...` are not understood inside Python, Node or PowerShell code; use `cygpath -m`.
