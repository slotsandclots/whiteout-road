# Signs, papers and posters

Everything printed or written in the world: road signs, shop signs, posters, newspapers, letters, maps, wall writing, and Cora Dahl's pages of 1911.
All of it is made by the code in this folder. Nothing comes from a pack, no brand or person is real, and the place names are the game's own (`data/map.json`).

| File | What it does |
|---|---|
| `road.py shops.py papers.py notes.py maps.py cora.py walls.py` | the pieces: words, layout, size in millimetres, how worn each one is |
| `cora.json` | the words of the 1911 pages. They belong to `data/names1911.json`; if that changes, change this too |
| `press.py [ids]` | lays a piece out as a web page and prints its ink (needs Chrome) |
| `age.py [ids]` | makes worn paper, metal or wood of it: colour, normal, ORM |
| `photos.py [names]`, `photos_print.py` | the photographs, taken of small models made here, and the printing dots or photocopy |
| `models.py` | the pieces as models: sheets with folds, signs with posts, boards, frames, a clipboard, cloth, a trail post, labels of tins |
| `look.py <scene> [draft]` | pictures of the pieces in a scene: `ansel signs shops notes cora chart verse first_wall first_table woods lobby shelf finds post yard carrow train` |
| `export.py` | FBX, textures and `print.json` for Unreal, in `<work>/export/print` |
| `import_print.py [ids]` | runs inside Unreal: brings all of it, or some, to `/Game/Own/Print` |

## Making it again
Needs Python with `bpy`, `numpy`, `scipy`, `opencv-python` and Chrome. `PRINT_WORK` is the work folder, outside the repository; the fonts named in `press.py` go in `<work>/fonts`.
`look.py` also needs the snow trees and floor boards of `tools/vehicles` and `tools/rooms` in `<work>/ext`.

    python3 look.py woods && python3 photos.py
    python3 press.py && python3 age.py && python3 export.py

## Bringing it into Unreal
Not done yet: nothing here has been seen in Unreal, and `import_print.py` has not been run.
Unpack `signs-papers/print-import.zip` (project files) to `_blender/import/print` next to the Unreal project, then run

    UnrealEditor-Cmd WhiteoutRoad.uproject -EnablePlugins=PythonScriptPlugin -run=pythonscript -script="<repo>/tools/print/import_print.py road_ansel_112 missing_ruth shop_kessler wall_verse list_names"

for a first look at five kinds, and without names for everything. The last line must read `0 faults`; it checks the size and side of every model.
With everything loaded at once the textures take about 280 MB; the game loads only those that are near.

- Models are `/Game/Own/Print/SM_Print_<id>`, in centimetres. The printed side faces +Y, x is to the right of the reader, z is up.
- Papers, boards, frames and wall writing have their origin in the middle of the side that touches the wall. For a table, tip them back by 90 degrees.
- Road signs stand on their own posts, origin on the ground; the posts go 40 cm into it. Boards have no posts: `sign_road_closed` and `sign_detour` are for a barrier.
- The names of the stops belong at right angles to the track, at least 4 m from its middle, so that they can be read from the train. `station_stillwell` is larger than the rest because it goes by twice. Only the front is printed: put two back to back where both directions matter.
- The `can_*` papers slip over the tins of `tools/props/supplies.py` (radius 3.75, height 11), origin at the foot of the tin.
- Paper has a plain back. Nothing has a collision shape.

## Which piece belongs to which event

| Event | Piece |
|---|---|
| Forest | `map_hollow` (the circle: "Hollow Pine. Stove. No sea."), `post_trail` at the trail, `sign_hollow_pine` over the cabin's door (140 x 34), `map_trails` over the workbench, `door_notches` on the door frame |
| City | `bus_ticket_carrow` and `bus_ticket_carrow_back`, `town_carrow`, `street_alder`, `street_union`, `bus_stop`; `stone_alder` and `glass_214` at the apartment house, `board_knock`, `list_doors`, `mail_row_1` to `4` (130 x 2.4, ten boxes each); `house_rules`, `list_supper` and the tins `can_*` in the kitchen on the third floor; `list_tower` in the lobby of the far tower |
| City, shops | for `tools/buildings/downtown.py`: A `shop_cafe`, `shop_shoes`; B `shop_news`, `shop_dentist`; C `hotel_canopy`, `hotel_upright` twice, `shop_barber`; D `shop_records`, `shop_wash`; E `shop_loans` |
| Train | `station_ellis_yard` and the other stops on posts, `station_ellis` on the station's own boards (298 x 42); `map_line`, `list_count`, `notice_car`, `plate_cab`; `train_line`, `train_1126`, `train_614`, `train_617`, `train_622` on the paint |
| Towns inland | `banner_fair` over the street of Coldwater (750 wide), `board_go_away` and `board_unless_cold` at the hermit's |
| Find `chart` | `find_chart`, half unfolded, 60 x 45 cm |
| `r_names` | `list_names`, on its clipboard, `board_names_stop` on the chain |
| `s_beds`, `s_ferry` | `sign_motel_road` and `sign_vacancy` on the tall sign, `sign_river_ferry` |
| `s_schoolbus` | `note_schoolbus` |
| "Don't sing it back" on a wall, and the answer | `wall_verse`, `wall_answer` |
| Marks for every day, the army's number, pictures of the sea | `wall_tally`, `wall_army`, `frame_sea_1` to `3` |
| Notes on a box, on supplies, by a bell | `note_stopped_for_me`, `note_coming_back`, `note_bell` |
| `s_mail`, `s_pins`, `s_honesty` | `letter_tom_1` to `3` and `envelope_tom`; `map_pins` and `note_ruth_*`; `note_take_need` |
| `s_nursing`, `s_rink`, `s_train`, `s_wedding`, `s_beds`, `s_school` | `list_hillcrest`, `notice_rink`, `list_freight`, `order_of_service`, `card_motel`, `list_gym` |
| Toby left behind | `note_toby_1` to `4` |
| The clipping about Dale, Vivian's passes, the letter for a mother | `clipping_dale`, `ferry_pass_vivian` and `ferry_pass_blank`, `note_mother` and `envelope_mother` |
| `y_school` to `y_last` | `cora_school` to `cora_last`; the marks on the farmhouse door frame are `wall_cora_heights` |
| The ending with the names | `railroad_page`, then `railroad_page_crossed` |

## Licences
- Fonts: from Google Fonts, all under the SIL Open Font License or the Apache License 2.0. The font files are not in this repository; only printed words are.
- Faces in the photographs: mixed from the base mesh and targets of MakeHuman (CC0), downloaded when `photos.py` runs. They are nobody's.

## Real ones that were looked at
Only for size, wording and layout; nothing is copied from them.
- [Station signs](https://www.trains.com/mrr/how-to/prototype-railroads/tips-for-modeling-station-signs): letters about 30 cm high, on posts, at right angles to the track.
- [A conductor's count of 1942](https://research.nprha.org/Operations/NP_Forms/4233_Conductor%27s_Report_of_Troops,_National_Guard,_Navy,_Marine_Corps,_or_CCC_Personnel_Carried_1942-03.pdf): the line above the table with train and destination, and the form's number.
