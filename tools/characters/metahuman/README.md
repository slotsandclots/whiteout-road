# MetaHuman through Unreal's own MCP server (UE 5.9)

Tried on 22 December 2026 with one test person, Toby. First pictures: `docs/metahuman-test-1/` (left: the game, right: the test).

## Connecting

Start the editor with `-ModelContextProtocolStartServer -EnablePlugins=MetaHumanCharacter,MetaHumanGenerator,EditorToolset,PythonScriptPlugin`.
The `.uproject` stays as it is. Address: `http://127.0.0.1:8000/mcp` (streamable HTTP, no token). It accepts any program on the PC
and can run Python in the editor, so close the editor afterwards. For Codex, in `config.toml`:

    [mcp_servers.unreal-mcp]
    url = "http://127.0.0.1:8000/mcp"

With `AllMetaHumanToolsets` or `MetaHuman` (Animator) also on, Unreal fetches Python packages by itself on the first start:
121 MB downloaded, 458 MB in `Intermediate/PipInstall`. The list above does not do that. To stop it, add
`-ini:Engine:[/Script/PythonScriptPlugin.PythonScriptPluginSettings]:bRunPipInstallOnStartup=False`; with `MetaHuman` alone it then fetched nothing.

## What works by script

- Real tools (`MetaHumanToolset`): create, body shape, skin tone, eye colour. The rest is Python, `MetaHumanCharacterEditorSubsystem`.
- **Face shape works.** `translate_face_landmarks`: small steps, each gives only part of what is asked. The points are numbered
  differently on each person: choose them by position. Do not write `set_face_model_coefficients` by hand.
- **Our own heads can be carried over.** `match_head.py` writes the points; then in Unreal, on a character open for editing:
  `p = unreal.MetaHumanCharacterFitToVerticesParams(); p.head_vertices = [unreal.Vector(*v) for v in points]`,
  `fit_state_to_target_vertices(c, p)`, `commit_face_state(c)`. Done for Toby. The other five were only paired (95 to 99 % of the points), not built.
  `import_from_template` refuses our heads (UV match) or scrambles them (`match_vertices_by_u_vs = False` reports success).
- Hair, eyebrows, clothes: `set_single_slot_selection`. `try_add_slot_selection` leaves the old one on as well.

- In the editor, strand hair is drawn only in the first scene after a start, and only once that style has been prepared. Save, restart, then take pictures.
- The editor grows to 17 GB with several people loaded. One at a time.

## Second test, 22 December: a finished person who speaks

Pictures and film: `docs/metahuman-test-2/`. Files: `/Game/MetaHumanTest` on Noble's PC, about 1 GB, outside git, used by nothing in the game.

- **Sign-in:** none was needed. The editor used the sign-in Epic had stored. Rig 6 s, textures 8 s.
- **Build:** `request_auto_rigging` (JOINTS_ONLY), `request_texture_sources`, `build_meta_human`. The rig freezes the face shape: finish it first.
  `build_meta_human` raises an error about `Face_ControlBoard_CtrlRig` ("Cannot break link"), yet the log says "assembly succeeded"
  and everything is there. Save the packages afterwards.
- **Use HIGH, not MEDIUM.** MEDIUM throws the hair strands away and leaves plastic-looking strips. HIGH: 531 MB (285 MB the person,
  246 MB shared parts). MEDIUM: 349 MB (103 + 246). The present Toby: 114 MB. Whether several people can use one shared folder was not tried.
- **Memory:** building with a scene open left 0.2 GB free. In a freshly started editor with no scene it stayed above 5 GB at the points looked at.
- **Hair colour and shine** can be set on the built materials (`hairMelanin`, `hairRedness`, `HairRoughness`, `Spec0`, `Spec1`).
- **Voice to face works offline**, 2.6 s for 8 s of speech, nothing downloaded. Plugin `MetaHuman`, `generate_animation_from_audio`,
  `export_performance_animation_sequence` onto the face mesh. The game's voice files are ADPCM; they were unpacked to plain WAV first.
  It gives mouth, brows and head, but hardly a blink and no glances. Those, and the fear, were added by hand as curves.
- **His jacket fits.** `SK_Toby_Outfit` has the same bone names (only helper bones are missing on the body). With
  `set_leader_pose_component(Body)` it follows the arms. Seen in one pose only, not walking. Hands and neck still need the body under it.
- **Cost on the RTX 4090**, 1920x1080, one person at full detail, time added to an empty scene, median of 4 x 60 renders:
  close-up 1.8 ms (present Toby 1.6), whole body 1.1 ms (present Toby 0.7). Without the cost of the animation. Graphics memory was only
  read off roughly: a few hundred MB. Force the detail level when measuring, or the coarse far version is measured.
- **Filming in the editor:** spawn, wait until the face has bones, then set `set_update_animation_in_editor(True)` and check that the jaw moves.
  The person is rebuilt while loading and otherwise stands still.

### Still weak

- **Age.** Two rounds (`shape_toby.py`), and fresh readers still guessed 24 from the front and 19 to 27 from the side. He must read as 15.
- Dark hollows above the eyes when he blinks; skin too smooth; neck yellower than the face; pale eyebrows.
- Only a studio test. Not tried in a scene of the game, nor with the body walking.
- The other five heads were only paired, not built.

## Third test, 22 December: the shape, before Unreal

Noble on test 2: "Eyes and face are too big and wide respectively". Measured from the front, one eye was 24.2 % of the face width; the standard head has 19.0 %.
`shape_toby.py` now starts from the standard MetaHuman head with a quarter of our Toby in it, not from our head (that one carried puffy cheeks and lumps along).
Result against test 2: one eye is 20.0 % of the face width, the eye itself 22 % narrower, the face 6 % narrower at the eyes and 11 % at the jaw. (A first try left the width at the eyes unchanged.) Picture: `docs/metahuman-test-3/shape.jpg`.
Our own head with the same corrections (eye 20.3 %, face 6 % narrower at the eyes) kept the puffy cheeks and was dropped after the grey picture.
`match_head.py` also writes `OUT_mesh.json` (standard head and faces), so shapes can be drawn and measured in Blender without Unreal.
Not done yet: hair, skin, rig and film. Unreal needs 9 to 18 GB; do not start it while another editor (Unity) is open.

First look in Unreal: the shape is on `MH_Toby` and saved (test 2 without its rig is replaced; the finished test 2 build in `High/` is untouched). `docs/metahuman-test-3/work-in-progress.jpg` has the new shape with the old hair style, lighter hair and more redness.
Still to change there: hair onto the forehead, softer brows, neck yellower than the face. Hair, eyebrows and their colour must be set on `get_preview_collection(c)` and written back with `on_edit_preview_collection(c)`. Set on `c.internal_collection`, the next edit puts the old hair back, and saving still says it worked (that happened here). Always read the name of the hair really worn. `wear_hair.py` does it; it runs inside the editor and reads `one.json` ([tag, style]).
Memory: editor 8 GB with the character loaded, 11 to 12 GB with him in the photo scene. If another project holds port 8000, start with `-ModelContextProtocolPort=8017` and check the project name first.
Hair tried: `WI_Hair_M_SideSweptFringe` is on Toby now, but too long, and Melanin .5 is blond; `Eyebrows_M_Natural` at .42 nearly vanishes. He read as a woman. Next: `WI_Hair_S_SideSweptFringe` at .74, eyebrows .85, less red cheeks. Not saved yet.
Fitting a new style takes about 10 GB for a moment, more than was left beside a Unity job (stopped three times, 22:07 to 22:12). Photographing a fitted style takes 10.7 GB. Nothing is lost by a stop before the save.
