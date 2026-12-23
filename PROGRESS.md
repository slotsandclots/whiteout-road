# Where the work stands

## Milestone 3: cinematic pass, sound, voice-ready, art slots: done
See README ("Cinematics", "Voices") and ART.md.

Left for later:
- Openings other than the Wreck (avalanche, checkpoint, hospital, ice road, funeral): not built, by design.
- The harbour arrival as an acted sequence; the mirror last look is a framed shot, not an acted sequence.
- Art slots `snowbank`, `cabin_wall`, `cabin_kit` are listed but not placed by the game yet.
- Breath fog.

## Voices: generated (synthetic placeholders)
`GenerateVoices.bat`, `data/voices.json`, `tools/README.md`, `THIRD_PARTY.md`. The tool itself is in `tools/tts` (git-ignored).
Not voiced: six sentences that list up to five names in any order (mirror, marshal), about 630 wordings.
`GenerateVoices.bat --all-wordings` would make them.

## Milestone 4: real art through Unreal's own MCP server: waiting for a Fab sign-in
- Verified: starting the editor with `-ModelContextProtocolStartServer` serves MCP at http://127.0.0.1:8000/mcp
  (tools `list_toolsets`, `describe_toolsets`, `describe_tools`, `call_tool`). Toolset `FabToolset.FabToolset`:
  `SearchFabListings` works signed out; `SearchFabMyLibrary` / `InstallFabListing` answer "Not signed in to Fab".
- The owner has to sign in to Fab inside the editor (Window > Fab) and accept the licence once. Never sign in for them.
- MetaHumans: `MetaHumanGenerator` toolset (engine plugin, off for this project) can create a character and set
  body, skin and eyes, not the face; MetaHuman core data is installed; rigging goes through Epic's cloud service.
- Then: `FindArt.bat write`, verify in a `-game` launch, close the editor (the MCP server has no authentication).

### Update: Megascans in, MetaHuman route proven (Walt test)
- Fab sign-in done by the owner. Five free Megascans at the "low" tier are in `Content/Fab` (local only) and in `data/art.json`.
  No free standing conifers on Megascans; trees stay stand-ins.
- MetaHuman route that works from script (editor started with `-ModelContextProtocolStartServer`, plugins
  `MetaHumanGenerator` + `MetaHumanCharacter` enabled in the .uproject, Python through the MCP `execute_python` tool):
  create a `MetaHumanCharacter` asset with `MetaHumanCharacterFactoryNew`; `try_add_object_to_edit`; `commit_skin_settings`;
  `request_auto_rigging` (JOINTS_ONLY, non-blocking; opens Epic's device sign-in page the first time, owner approves);
  `request_texture_sources`; `build_meta_human` (OPTIMIZED, LOW); `save_dirty_packages`.
  Result: `/Game/MetaHumans/Source/Unpacked/Walt/BP_Walt`, 225 MB. `FindArt.bat write` picks it up.
- Walt as built is bald, in underwear, in the arms-out pose: no hair, clothes or idle pose yet. His slot is left empty
  and the two plugins are switched off again in the .uproject until that is solved.
- Do not write face coefficients by hand: `get_face_model_coefficients` is not a zero-centred list.

### Update: Walt from a preset, body and hair by script
- Better start than a blank character: duplicate `/MetaHumanCharacter/Optional/Presets/Walter` (29 preset people ship)
  to `/Game/MetaHumans/Source/Walt`. It brings an aged face, grey hair and the default garment.
- Body: `get_body_constraints` -> change copies -> `set_body_constraints(new list)` -> `commit_body_state`.
  If already rigged, call `remove_face_rig` first, then rig and build again, or the build keeps the old body.
- Hair/beard/brows: `collection.try_add_item_from_wardrobe_item(slot, WI_asset)` then
  `instance.set_single_slot_selection(slot, key)`; items under `/MetaHumanCharacter/Optional/Grooms/Bindings`.
  Colour: scalar `WhiteAmount` / `hairMelanin` on the built hair material instances.
- Clothing that ships: one T-shirt and shorts only. No winter wear, no body idle animation. Epic has free
  MetaHuman outfits on Fab (Techwear Outfit, Clothing Construction Presets); not downloaded, owner to decide.
- Close-up photos without the game: spawn BP_Walt in the editor and use a SceneCapture2D + export_render_target
  (high-res screenshot does nothing when the editor window is not drawing).
- State: Walt's files are local (314 MB), his slot is empty and the plugins are off in the .uproject.

### Update: Walt dressed and in the game
- Epic's free "MetaHuman Techwear Outfit" (Fab listing 9e04c752-..., format `metahuman`, 399 MB, local only in
  `Content/Fab/MetaHuman`). Importing it needs the MetaHuman plugins enabled, or Fab cancels the import.
  Wear it with `try_add_item_from_wardrobe_item('Outfits', WI_OA_techwearOutfit)`; colours are vector parameters
  (`C_color`, `diffuse_color_1/2`, `B_diffuse_color_1`) on the built garment material instances.
- `WRPoseAnim.h/.cpp`: a code-only animation stand-in that holds a character Blueprint's Body in a relaxed standing
  pose (arms down); `DressFigure` applies it. No animation asset needed.
- `walt` slot filled, MetaHuman plugins enabled in the .uproject. Game start is about 36 s with them.

### Update: MetaHuman route on hold
- Owner's verdict after playing: Walt looked bad and stiff next to the low-poly figures. Walt's slot is empty again,
  the MetaHuman plugins are off, and his files and the Techwear outfit are deleted from the project (both can be
  made or fetched again with the steps above). The five Megascans stay.
- `WRPoseAnim` stays in the code; it only acts when a character Blueprint is put in a slot.

### Update: realistic wreck opening (branch `wip/realistic-wreck`)
- The wreck has a second, realistic look (`WRWreck.cpp`); the low-poly one stays as the fallback. See `ART.md`.
- After the crash the survivors come out through the broken windscreen one at a time, dazed, while the bus radio breaks up
  (`data/moves.json`, `data/radio_lines.json`). Walt stays pinned at the wheel until the salvage step frees him. Nothing here
  changes a rule or an outcome.
- Radio lines share the narrator's queue, so the two never talk over each other.
- Set materials on a mesh before registering it: changing them afterwards is the likely cause of a rare crash at start-up.
- `tools/anim` holds an earlier set of movements that the game does not use.
