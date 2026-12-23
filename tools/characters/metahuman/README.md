# MetaHuman through Unreal's own MCP server (UE 5.9)

Tried on 22 December 2026 with one test person, Toby. Pictures: `docs/metahuman-test-1/` (left: the game, right: the test).
The test asset is `/Game/MetaHumanTest/MH_Toby` (about 9 MB), only on Noble's PC. Nothing in the game uses it.

## Connecting

Start the editor with `-ModelContextProtocolStartServer -EnablePlugins=MetaHumanCharacter,MetaHumanGenerator,EditorToolset,PythonScriptPlugin`.
The `.uproject` stays as it is. Address: `http://127.0.0.1:8000/mcp` (streamable HTTP, no token). It accepts any program on the PC
and can run Python in the editor, so close the editor afterwards. For Codex, in `config.toml`:

    [mcp_servers.unreal-mcp]
    url = "http://127.0.0.1:8000/mcp"

With `AllMetaHumanToolsets` or `MetaHuman` (Animator) also on, Unreal fetches Python packages by itself on the first start:
121 MB downloaded, 458 MB in `Intermediate/PipInstall`. The list above does not do that.

## What works by script

- Real tools (`MetaHumanToolset`): create, body shape, skin tone, eye colour. The rest is Python, `MetaHumanCharacterEditorSubsystem`.
- **Face shape works.** `translate_face_landmarks`: small steps, each gives only part of what is asked. The points are numbered
  differently on each person: choose them by position. Do not write `set_face_model_coefficients` by hand.
- **Our own heads can be carried over.** `match_head.py` writes the points; then in Unreal, on a character open for editing:
  `p = unreal.MetaHumanCharacterFitToVerticesParams(); p.head_vertices = [unreal.Vector(*v) for v in points]`,
  `fit_state_to_target_vertices(c, p)`, `commit_face_state(c)`. Done for Toby. The other five were only paired (95 to 99 % of the points), not built.
  `import_from_template` refuses our heads (UV match) or scrambles them (`match_vertices_by_u_vs = False` reports success).
- Hair, eyebrows, clothes: `set_single_slot_selection`. `try_add_slot_selection` leaves the old one on as well.

## What does not, or is not known

- Rig (`request_auto_rigging`) and sharp textures (`request_texture_sources`) need Noble's Epic sign-in. Without the textures
  `build_meta_human` refuses, so there is no character for the game yet. Not tried.
- Hair colour: `get_instance_parameters` came back empty, so hair and eyebrows kept their own colour.
- In a hidden editor, strand hair is drawn only in the first scene after a start, and only once that style has been prepared. Save, restart, then take pictures.
- Only one outfit is included (T-shirt and shorts). In the pictures he wears the game's jacket, just stood in place.
- Audio to face (`GenerateAnimationFromAudio`): the models are on the disk and nothing in it mentions a sign-in. Read, not tried.
- The editor grows to 17 GB with several people loaded. One at a time.
