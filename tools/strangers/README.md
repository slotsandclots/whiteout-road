# Two strangers in Blender

The fisherman and the student, dressed, made with the scripts of `../characters` before Noble chose MetaHumans (Dec 23). Finished and kept. `people.py` still holds recipes for the others: trucker and teacher came out well but were not
finished, nurse, mailman, man from the jail and bride failed on their clothes or faces.

`make.py` runs the scripts of `../characters` for a stranger who borrows a body, without changing them. `mix.py` mixes the heads of the city
pack, `heads.py` puts them in one order. All of it needs the exported pack in `CHARACTER_WORK`, which is Epic's and not in git, and so are the
finished models. Known fault: the tips of the fisherman's shirt collar poke through his coat.

## The eleven newest survivors

They have own models from here on (Dec 26: made in Blender, one shown before the rest). `gus` is the first. Order for him, each as `make.py gus <script>`:
`body.py`, `face.py`, `heal.py`, `glasses.py`, `coat_sim.py`, `coat.py`, `pants_sim.py`, `pants_build.py`, `wet.py`, `boots.py`, then `look.py full,front,face,crown` and `export.py outfit hat face`. `bonecheck.py` does not work for strangers yet, so the bones of the export are unchecked.
- `heal.py`: the pack's heads are torn along the crown under the hair. Anybody `bald` gets a strip of sound skin laid over it.
- `glasses.py`: spectacles, stored as the person's hat. Without lenses, because the cloth material is not transparent.
- `wet.py`: trousers that stood in water, up to `wet` metres. Run `pants_build.py` first every time, it paints over the finished picture.
- `soft_collar`: a fleece collar that lies on the shoulders. The older one stands up like a ring.
- The colour of the skin in the pictures is only for the pictures; in the game the pack's own skin lies on the face.

The other ten (`priya holt lucille sam agnes joss tove emil conrad june`) are made the same way; with a hat run `cap.py` after `glasses.py`. New words in their recipes:
- `neckline`: what shows in an open coat, `v` (hospital gown), `tie` (shirt and tie), `priest` (`neckline.py`).
- hair `comb`: where the parting lies; `count`: how much hair, kept low enough that every face file stays under 25 MB.
- wear `cross` (ski patrol), `even_uv` (when a sleeve loses its texture), face `blush`, beard `only='shade'` (picture only).
- `pants_top`: trousers are cut off above this height. Needed when the belly comes through a short coat.

Not done for any of the eleven: nothing was tried in Unreal, they are missing in `../characters/import_person.py`, no mouth has been seen talking, and only Gus was seen sitting and walking (his short coat bunches at the hip when he sits). Small faults left: a bit of coat inside Joss's collar, a gap at Lucille's collar, hair through the back of Tove's hat.
