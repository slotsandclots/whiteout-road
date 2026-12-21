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
