# Bringing real art into Whiteout Road

The game runs with no art at all: every person, tree and prop has a stand-in made of basic shapes.
`data/art.json` has one slot per stand-in. Put the path of a real asset in a slot and the game uses it;
leave it empty (or point it at something that is not on this machine) and the stand-in stays.

Art is **local only**. `WhiteoutRoad/Content/MetaHumans` and `WhiteoutRoad/Content/Fab` are not in the
repository (they are many gigabytes). Moving them into the repository would need Git LFS first.

## The slots

| Group | Slots | Takes |
| --- | --- | --- |
| characters | `walt` `mara` `dale` `irene` `toby` `vivian` | a MetaHuman Blueprint, e.g. `/Game/MetaHumans/Walt/BP_Walt` |
| characters | `stranger_male` `stranger_female` `raider` | any character Blueprint, skeletal mesh or static mesh |
| environment | `pine_tree_a` `pine_tree_b` `pine_tree_c` `rock_a` `rock_b` `guardrail` `campfire_logs` | a static mesh |
| environment | `fuel_can` `tin` `bottle` `medkit` `scrap` `crate` | a static mesh (the things you pick up on foot) |
| environment | `snow_ground` `road_surface` | a material or material instance (a Megascans surface) |
| environment | `snowbank` `cabin_wall` `cabin_kit` | reserved: listed and found by FindArt, not placed by the game yet |

Meshes are scaled to the size of the stand-in they replace and stood on the ground, whatever their pivot.
Characters are attached to the stand-in, so they are moved, hidden and laid down exactly as it was.
They do not walk or talk yet: a MetaHuman stands in its default pose.

## Step by step in the Unreal editor

1. Open `WhiteoutRoad/WhiteoutRoad.uproject` in Unreal Engine 5.9.
2. **MetaHumans.** Create the six people in MetaHuman Creator (Window > MetaHuman), named exactly
   `Walt`, `Mara`, `Dale`, `Irene`, `Toby`, `Vivian`, and add each to the project. They land in
   `Content/MetaHumans/<Name>/BP_<Name>`. Any further MetaHumans are offered to the strangers and raiders.
3. **Megascans.** Open Fab in the editor (Window > Fab), sign in, and add free Megascans assets to the
   project: one snow surface, two or three pines or spruces, two rocks, a log pile, a guard rail.
   Pick the lowest quality tier that looks right; they land under `Content/Fab/`.
4. Close the editor.
5. Run `FindArt.bat` to see what it found and which slot each thing would go in.
   Run `FindArt.bat write` to fill the empty slots in (it never overwrites a slot you set by hand).
6. Run `Play.bat`. The log (`WhiteoutRoad/Saved/Logs/WhiteoutRoad.log`) says, per slot, what was used
   and what fell back: look for lines starting `Art:`.

To set a slot by hand, right-click the asset in the editor, Copy Reference, and paste the `/Game/...`
part into `data/art.json`, then run `CopyData.bat`.

## The realistic wreck scene

The opening wreck has two looks, chosen by `look` in the `wreck` part of `data/art.json`: `realistic` or `lowpoly`.
Everything in the scene changes together. If any pack is missing on this machine the whole scene falls back to
low-poly, so the two are never mixed. `Play.bat -WRLowPoly` forces the simple look once. Other scenes are not affected.

It needs three free Fab packs, added to the project in the editor (local only, about 14 GB, not in the repository):

| Pack | Folder in `Content` | Used for |
| --- | --- | --- |
| Tileable Forest Road (Serkan CINAR, CC BY) | `TileableForestRoad` | the road |
| City Sample Vehicles (Epic Games) | `CitySampleVehicles` | the bus and the four cars |
| City Sample Crowds (Epic Games) | `CitySampleCrowd` | the people, their clothes, the luggage |

The pines come from the engine's own Procedural Vegetation Editor plugin. Who wears what is `data/wreck_people.json`.
The movements are this project's own (`data/moves.json`); no pack animation was copied into the repository.

Known limits: city clothes, not winter coats; the bus has a city bus paint job; the snowplow is a repainted refuse truck
without a blade.
