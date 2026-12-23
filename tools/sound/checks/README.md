# Checks without Unreal

- `run.sh`: mixes a scene from `scenes/` with the game's own mixer code. This is how the samples Noble heard were made. It says nothing about timing in play.
- `ear.py`: what Google's sound tagger (YAMNet) hears in a file. It needs the model `yamnet.tflite` and its class names, which are not in the repository; the paths at the top point to the machine where it was used. Take it as a hint: it calls a real storm "ocean" and shattering glass "glass", and it can't tell whether something sounds natural.
