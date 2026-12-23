# Horror sound, wip/horror-sound 3729955. Measured and read, never heard, not compiled
Must fix
1. The diner laugh doesn't exist: WRMoments.cpp plays di_laugh, nothing makes it, PlayOnce is silent about it (checked). Make it; warn in PlayOnce; validate.js should check names used in code.
2. Cues repeat what the acted scene already played: r_diner intro (bell, stools), lie (bell, footsteps after he sits), decline (bell after leaving), r_kid/stop (third door). Skip them when a cinematic played.
3. Diner hum and waltz return after silence or after leaving: UpdateAudio at the end of the cinematic. ask (silence at 5.6 s), decline (lamps out, in the car). Place and loops per choice.
4. Cues at the end of a line fall on the next line (gap 0.35 s, none if unvoiced; SWRHud.cpp:365): n_meeting/lamp knocks, r_broadcast page, r_voice breath, n_meeting sigh. A hold value.
5. Scenes about a sound have none: s_phone, n_ringing never ring, r_noise has no knock, s_dryers no dryers. n_ringing, n_left, n_ellen get warm campfire music (WRSound.cpp:84). n_snowmen has since been cut.
6. A radio switched off can come back: WRSound.cpp:179 calls UpdateAudio at the end of the music rest (checked; the condition SoundCues.Num() == 0 is true once cues have played). Restore the music channel only. r_voice/off, r_broadcast/fuse, stopped waltz.
Should fix: hall breathing smeared by the wide effect (0.67 to 0.40/0.31), wide 0; wide ignored on single sounds; the quiet starts at page open with the same drone in all 18 events and becomes a tell; n_boxes/eat cup after the line and at 0.25; solo players miss cues tied to companions' lines; crash_bus at 1.45 about 0.3 dB over full scale; TickCalls repeats at exact intervals against rule 5; opening the menu leaves long sounds running.
Holds: ids valid, no cue points to who is one over, no clicks or jumps at loop seams, 61 files 9.26 MB all made by our own script, loops duck 10.5 dB.
For a listener: do breath, murmur and wolves sound real; does the quiet frighten or feel like a dropout; does the crash hit.
