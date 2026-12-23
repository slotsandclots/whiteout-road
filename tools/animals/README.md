# The dog

A thin mongrel for the built stops with `_dog_` in the id and for the find "The dog". Made from nothing by three scripts, no downloaded parts.
**Not in the game yet:** it has not been imported in Unreal.

    python dog_make.py WORK        shape, paint, hair: dog_body.blend and the textures (Blender's Python with scipy, scikit-image, Pillow)
    python dog_rig.py WORK         skeleton, skin, movements: dog.blend and dog.fbx
    python dog_film.py WORK still out.jpg      or: film FOLDER

`dog_shape.py` holds the body in centimetres, `dog_make.py` the coat (`coat` colours, `length` hair), `dog_rig.py` the poses and movements as
short formulas. The finished files are in the project files under `characters/dog`, not here.

| | |
|---|---|
| Size | 56 cm at the shoulder, real scale |
| Mesh | about 96,000 triangles: body 18,500, hair 76,000, the rest eyes and mouth. One detail level. |
| Skeleton | 35 bones, at most 4 for each point; own skeleton, not Unreal's mannequin |
| Movements, 30 a second | loops: idle, growl, wag, walk, eat, lie, sleep. Once: bark, lie_down, get_up, idle_to_growl |
| Walk | on the spot; move the dog 41 cm a second |

## Import in Unreal
1. Import `dog.fbx` as skeletal mesh with a new skeleton and all animations. No materials, no scale. Check the height: 56 cm at the shoulder. On snow, let the
   paws sink 2 to 4 cm.
2. `body_colour` is sRGB. `body_rough` and `body_normal` are not; turn the green channel of the normal map over (Blender writes OpenGL).
3. Four materials:
   - `M_Dog`: colour, roughness, normal.
   - `M_DogHair`: masked, two-sided; opacity is the alpha of `tuft`. Colour is `tuft` x 4.2 x vertex colour. Keep the normals of the file: they
     follow the body, so that the tufts are lit like the coat.
   - `M_DogEye`: `eye`, roughness 0.04.
   - `M_DogMouth`: vertex colour, roughness 0.28.
4. Let Unreal make lower detail levels. Seen from afar the hair part can be left out.

## Not proven, or weak
- Everything about Unreal: import, look of the hair, speed. The pictures come from Blender.
- The eyes don't blink and the lips don't lift when it growls.
- Lying down, the thigh looks thin beside the body, so film it from the front or from its back. An independent reviewer gave 6.5 out of 10 at
  3 metres, 7.5 standing and walking, before the last fixes (jaw, eating, chest).
- There is no snow on the coat.
- Movements are calculated, not recorded: there is no trot or run and no turning on the spot. "It moved over" can be done with get_up and walk.
