# Walt: what was exported from Unreal, and how he is built

Export folder on Noble's PC: `F:\Whiteout Road\_blender\export\` (62 MB, kept out of git, uploaded nowhere).
Blender on the PC: 5.2.6, `C:\Program Files\Blender Foundation\Blender 5.2\`.

## The body
City Sample Crowds has no full body under the clothes. `m_tal_ovw_body` is only the two hands. `m_tal_ovw_base` is a one-triangle dummy that carries the animated skeleton. Neck and upper chest belong to the face mesh. The clothes are the torso and legs: measure the bulk from `shirt_open_collar.fbx` (belly about y +24 cm) and `slacks.fbx`.

## Files (skeletal FBX with LODs unless noted; assets under /Game/CitySampleCrowd/Character/Male/)
| File | Asset | Skeleton |
| --- | --- | --- |
| base.fbx | OverWeight/Meshes/m_tal_ovw_base | SK_Base |
| body.fbx (hands) | OverWeight/Meshes/m_tal_ovw_body | metahuman_base_skel |
| walt_face.fbx | m_002/Face/m_002_nrw_FaceMesh | Face_Archetype_Skeleton |
| shirt_open_collar.fbx | m_tal_ovw_buttonOpen | SK_Base |
| blazer.fbx | m_tal_ovw_turtleneck_blazer | SK_Base |
| slacks.fbx | m_tal_ovw_slacks | SK_Base |
| loafers.fbx | m_tal_ovw_loafers | SK_Base |
| walt_jacket_fitted.fbx | /Game/Outfits/Fitted/SK_Walt_Coat (1 LOD, the moulded jacket) | SK_Base |
| chullo_hat.fbx | static mesh | none |
| textures\*.png | at most 2K | |

Skeletons are in `/Game/CitySampleCrowd/Character/Shared/Rig/`. New clothing must be skinned to SK_Base with bone names unchanged. Centimetres, Z up, facing +Y, A-pose.
Crowd clothes have no base colour picture: colour and pattern are computed in the material, so there are only normals and packed masks. Skin colour comes from a shared chart (SourceU, SourceV), so there is no face base colour PNG.

## In the game
`data/wreck_people.json`, `people.walt.parts`, in order Base, Body, Top, Coat, Bottom, Shoes, Face, Mustache, Beard; the hat under `wear`. Built by `AWRDirector::AddRealPerson` in `WRWreck.cpp`, also used by `WRIntro.cpp`. A new part is one line in the JSON.
See it with `-WRFaces=walt -WRFaceFar=200 -WRFaceTurn=0 -WRFaceUp=150`.

## Why the present jacket looks moulded
Each vertex was moved to Walt's bones, pushed to a constant 0.9 cm outside the shirt (1.7 cm at the sleeves), and given the blazer's skin weights. The gap follows the belly, so there is no drape, no weight in the hem and no slack.
The new one needs 4 to 8 cm of ease at chest and back, a fall straight down from the fullest point of the belly, folds of its own, thickness at hem and cuffs, and ideally its own weights.
Hat: static, scaled 1.21 / 1.14 / 1.08, fixed to the face mesh's `head` bone. Narrower than that, the ears came through.

## Face
The jaw moves by bones: `FACIAL_C_Jaw` (under `FACIAL_C_FacialRoot`, under `head`), lower lip `FACIAL_C_LowerLipRotation`, and the full MetaHuman lip bones (892 bones). No facial morph targets, only `Frosty_ovw` and `Frosty_unw`. Animated by `ABP_CrowdCharacter_Head` and `Face_PostProcess_AnimBP`.

## Licence, not yet checked in the exact wording
City Sample is understood to be for Unreal projects only. The Survivor jacket is marked "no use with AI", which its licence defines as training or developing generative AI. Do not feed these meshes or pictures to an AI generator, and keep derived meshes out of git and off `previews`. Check the City Sample wording before anything built on it is published.
