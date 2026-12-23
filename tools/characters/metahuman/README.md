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

## Third test, 22 December

Noble on test 2: "Eyes and face are too big and wide respectively". Measured from the front, one eye was 24.2 % of the face width; the standard head has 19.0 %.
`shape_toby.py` now starts from the standard MetaHuman head with a quarter of our Toby in it, not from our head (that one carried puffy cheeks and lumps along).
Result against test 2: one eye is 20.0 % of the face width, the eye itself 22 % narrower, the face 6 % narrower at the eyes and 11 % at the jaw. (A first try left the width at the eyes unchanged.) Picture: `docs/metahuman-test-3/shape.jpg`.
Our own head with the same corrections (eye 20.3 %, face 6 % narrower at the eyes) kept the puffy cheeks and was dropped after the grey picture.
`match_head.py` also writes `OUT_mesh.json` (standard head and faces), so shapes can be drawn and measured in Blender without Unreal.

Age, guessed by fresh readers who saw one picture each: this shape read as 27 (front) and 19 (three-quarter). They named the long middle face, the strong nose, the heavy brows, the chin and the neck.
`younger_toby.py` corrects those after `shape_toby.py`: shorter from the eyes to the chin, smaller nose with a lower bridge, flatter brow, smaller chin, slimmer neck. Eye size and face width stay as Noble approved them (one eye 20.1 % of the face width). With that and thinner brows, two new readers guessed 16 and 13, a boy both times. No further correction round was used on the shape.
Pictures next to the Toby in the game: `docs/metahuman-test-3/compare.jpg`, camp light: `camp-night.jpg`, film with his voice: `toby-speaks.mp4`.

What is saved on `MH_Toby`: hair `WI_Hair_S_SideSweptFringe` (melanin .70, redness .14, roughness .68), brows `WI_Eyebrows_S_FlatThin` (melanin .97, redness .08), face texture 27, joints-only rig. Texture 92 gave the yellow neck; the neck belongs to the face texture, the body texture index has no effect on it. The build in `/Game/MetaHumanTest/High` is this Toby; test 2 is replaced there. On its hair materials roughness is .62, Spec0 .2 and Spec1 .3, set after the build; a new build resets them.

Traps:
- Hair, brows and their colour must be set on `get_preview_collection(c)` and written back with `on_edit_preview_collection(c)`. Set on `c.internal_collection`, the next edit puts the old hair back, and saving still says it worked. Always read the name of the hair really worn. `wear_hair.py` shows how (it runs inside the editor and reads `one.json`: [tag, style]; its styles and colours are from an earlier try).
- The face of the built character only moves in the editor when every skeletal part has `set_update_animation_in_editor(True)` and always ticks. The face alone is not enough. Check a lip bone (`FACIAL_C_LowerLipRotation`): `FACIAL_C_Jaw` does not move with this rig even when he speaks.
- Memory: 8 GB with him loaded, 11 GB in the photo scene before the build, 17.4 GB for a moment during the full build. Windows could then promise only 0.8 GB more, so build with other editors closed.
- If another project holds port 8000, start with `-ModelContextProtocolPort=8017` and check the project name first.
- Hair tried and dropped: `M_SideSweptFringe` (too long, read as a woman). Brows dropped: `M_Natural` (too arched), `M_Dense` (too heavy).

Movement, one fresh reviewer (sheets of single moments, not the film played): about 14, a boy, nothing broken in the face, 6 out of 10 for the face alone. Weakest: fear did not reach the eyes and forehead, half-closed lids looked sleepy and closed lids lack a clear lash line, the mouth stood open between the lines.
`act_toby.py` (runs inside the editor) answers that with wider eyes, quicker full blinks, a mouth that closes in the pauses and even mouth corners. `toby-speaks.mp4` is that second version. It was looked at in twelve single moments and not reviewed again.
Still weak: waxy skin, faint brows, grey temple, lower teeth look like one strip, hair reddish by firelight, no lash line on closed lids, and his present jacket (faceted hood, torn edges, does not move with the neck).
Not tried: a scene of the game, his body and walking, playing the film with sound to judge lips against voice.
