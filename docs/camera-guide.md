# Whiteout Road camera guide

Copy, for whoever works in the repository, of the document of Dec 22 2026 (https://claude.ai/artifact/Div3PGFmfyZB5Qb4xtW61t, may need Noble's
sign-in). How it is built: `docs/camera.md`. Claude's proposal; Noble asked for this kind of cinematography but has not approved the rules one by one.

Fear in these films comes from a calm camera that shows a little too much empty space, and from knowing when to break that calm.

## The seven rules

1. **Still is the default.** The snow moves, the people move, the frame does not. When the camera starts to creep, the player should feel that something has changed.
2. **Show too much room.** Put the person off to one side, with the dark space behind them. Leave that space empty most of the time.
3. **Keep the background sharp.** In wide shots the doorway, the tree line and the last stool are as sharp as the faces. The player starts to search the picture.
4. **Let threats be small and early.** Someone is a dot between the trees before anybody mentions them. No cut to them, no sound hit.
5. **Every choice gets one held picture.** All the people it concerns are in it, with whatever is at stake.
6. **Save the close-up and the shake.** A close-up is for a decision or a loss. A shaking camera is for someone who has lost control.
7. **The camera never gives away who is one over.** The framing treats every passenger alike, so nobody can solve the story by watching the lens.

## What the films and games do

We borrow methods, never shots, places or characters. The research used interviews and articles; the films themselves were not watched for it.

| Where | What they did | What we do with it |
| --- | --- | --- |
| [It Follows](https://filmmakermagazine.com/?p=93629) | About 80% on one 18 mm lens, deep focus, a distant person stays "a small dot in a wide frame". Pans and zooms ignore the actors | Strangers arrive small, in a sharp background, without a cut |
| [It Follows, on lighting](https://definitionmagazine.com/features/it-follows-shoot-story/) | Locked, distant shots; handheld only for the lead's own view. Nights lit so you can see far | Handheld only when somebody loses control. Something pale stays visible deep in the woods |
| [The Thing](https://theasc.com/articles/flashback-the-thing) | Warm rooms against blue nights, shaded lamps, dark ceilings and corners, flares as real light sources | One warm source per scene. Everything else is cold |
| [The Shining](https://theasc.com/articles/flashback-the-shining) | T5.6 to T8 in the snow maze, light from lamps inside the picture | Sharp corridors and aisles, straight down the middle |
| [Fargo](https://theasc.com/articles/fargo-cold-blooded-scheming) | "We moved the camera far less." Night road with no moonlight, only car light | The road at night ends where the headlights end |
| [The Hateful Eight](https://theasc.com/article/wide-wide-west-the-hateful-eight/) | One snowed-in room in a very wide frame, so you keep track of everyone behind the speaker | Camp and diner choices keep the whole group in view |
| [Until Dawn](https://www.mcvuk.com/development-news/creating-the-atmosphere-of-until-dawn/) | Strong light and dark, moonlight with small warm pools round people, lighting set per shot in cutscenes and choices | Cold world, warm people. Choices get their own light and framing |
| [Until Dawn's camera](https://www.avclub.com/haunting-ground-horror-game) | The game holds the camera, with people small in long views, so the player can't look round for safety | The player never steers the camera in a scene |
| [The Dark Pictures games](https://www.fangoria.com/original/getting-graphic-the-future-of-cinematography-is-a-blend-of-film-and-video-games/) | Every scene is shot for many outcomes, depending on who is alive | One arriving shot and one choice shot per event, then a short cutscene per answer |

A [Georgia Tech brain scan study](https://hg.gatech.edu/node/428521) used scenes from ten suspense films: at the tensest moments attention narrowed to the middle of
the screen. So the thing at the edge has to appear before the peak. At the peak, what matters goes in the middle.
Also read: [Supermassive on light, dark and cameras](https://www.unrealengine.com/developer-interviews/how-supermassive-games-redefined-itself-and-birthed-the-dark-pictures-anthology),
[camera techniques in Until Dawn](https://criticalvideogamestudies.com/horror-film-techniques-in-until-dawn/).

## How one event is filmed

1. **Arrive.** One wide, still shot, 5 to 7 seconds, 24 to 35 mm. People are small. Whatever will go wrong is already in the picture.
2. **Talk.** Closer on whoever speaks. In a calm scene the space is in front of the face, in a tense one behind the head.
3. **Choose.** The held picture: wide, sharp, everybody in it. After about four seconds the lens starts to close in, very slowly. (The game waits 5: `cam.wait`.)
4. **Pay.** One to three shots for each answer. The first shows the act, the last shows who has to live with it.
5. **Stay.** The last shot holds two seconds longer than is comfortable. Then the cut.

The arriving shot and the choice shot are shared by all answers, so each new answer costs one to three shots.

## Light and colour

One low warm light, from the side or behind, against a blue-black world.

- **Faces:** half lit, but the eyes still read. A thin cold edge on hair and shoulders separates people from the dark.
- **Darkness:** near-black, never pure black. The player should think they can almost see something.
- **Warm means people, not safety.** The diner is the warmest place on the road, and the wrong one to stop in.
- **Red is rare.** Tail lights, flares and one piece of clothing.
- **Snow and haze** thicken with distance, so a figure can come out of them without popping in.

## The diner, shot by shot (the plan; the model for other events)

| Moment | Picture | Lens | Camera |
| --- | --- | --- | --- |
| Arriving | From out in the snow, through the lit windows. Your people are small enough to count | 50 mm | Still, 6 seconds |
| The choice | The booth from the aisle, sharp from the nearest stool to the kitchen hatch. The empty place sits near the middle and nobody mentions it | 28 mm | Still, then a slow zoom |
| One place too many | Table height, along the plates as she lays them | 50 mm | Slides at counting speed, stops on the extra one |
| Someone sits down with you | From the far end, straight down the aisle. They come in small at the door and walk all the way | 32 mm | Still, one take |
| The laugh | All the locals at once. It stops, and so does the sound of the room | 28 mm | Holds 3 seconds, then zooms to the one who sits alone |
| Someone won't get up | Low, on the one still seated, while the others leave past the edges | 40 mm | Slow push |
| The check on the windshield | From inside the car: the paper is sharp, then the diner behind it. Its lights go out | 40 mm | Still, focus moves |
