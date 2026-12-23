# Block pictures of every camera

Shows what each camera in `data/scenes.json` sees, with the game's tilt (0.12 of the fov) and the bar at the top. People are pillars, vehicles and
buildings are boxes, the `set` of a scene is drawn from its props. No Unreal needed; a sheet takes about a second. Linux, g++ and Python with Pillow.

    mkdir -p /tmp/pv
    g++ -O3 -march=native -ffast-math -w -pthread tools/scenes/preview/rt.cpp -o /tmp/pv/rt
    python3 tools/scenes/preview/pic.py out.png 5 campfire:2 diner:0      (scene:camera, counted from 0; 5 = columns; run in the repo folder)
    python3 tools/scenes/preview/cam.py data/scenes.json                  (numbers per person: top above 0.97 is cut by the bar)

It does not know: imported meshes, trees, walls built in C++, light, weather, the text box, close-ups, and what `KeepsFacing` people turn to.
Written as a working tool during the camera work, not polished.
