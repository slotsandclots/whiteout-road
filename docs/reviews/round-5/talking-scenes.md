# Talking during cutscenes (PR 82, reviewed at d9e9b2e). Writing 8, timing 5, code: two must-fix. Read, not run in Unreal.
## Code must fix
1. WRTalk.cpp:93-98 with `Until = S.Length - 0.001f` (WRMoments.cpp 3858 4036 4251 4430 4451 4480 4536 4587 4607): scene is lengthened, Until is not. n_window/still 1: seven men vanish at 15.0, dark at 19.0; still 0: at 22, 2.9 s early. Treat an Until at the old end as "until the sequence finishes".
2. WRDirector.cpp:241-255 (checked): NewRun never resets SeqOver and bTextCut, so S.Tick(T + SeqOver) runs the next intro ahead of its cameras. Reset in NewRun and DebugClear.
## Code should fix
3. WRCine.cpp:688, SWRHud.cpp:486: "Subtitles: Off" ignored. 4. SWRHud.cpp:328 DoneClock = 1: impatient click lands on a choice; start at 0, 0.25 after a skip. 5. WRCine.cpp:658: skipping in the last line leaves its sound pending (n_meeting/answer 1). 6. Debug switch off does not restore old lengths (WRMoments.cpp:1790, 2833).
## Patterns
192 scenes leave 0.2-0.3 s after the last word: 0.8, after a sting 1.5. 93 have lines 0.1 s apart: at least 0.4, 1 after a shock. 92 have a shot over 7 s; g_emil 22, g_priya/take 19.5, g_tove 19, g_sam 18: cut in the middle. g_ approach: figure only 2.4 s, close cut 5.4 to 6.6.
## Lines before their picture, marks only (old -> new)
n_headlights "Doors. That's four" 7.5->11.0, raider ->14.4 | n_window/drive/2 "Five miles" 0.9->7.5, "That door's open" ->12.2, last ->15 | n_headlights/slip/1 "Stop the car. Count again" 3.2->8.5, replies 12, 16 | n_meeting/slip/1 "Everybody in?" 0.9->12.2, "Are we all home?" 7.6->17.8, "Who are you?" ->20.2 | r_voice/turn/2 "These are footprints" 0.9->8.9, next 14.6, radio 18.5 | r_voice/turn/3 "Don't look" 0.9->6.8, 9.9, 11.9 | n_ringing/go/0,1 operator 0.9->6.3, "Hello?" 10.6, "He can see you now" 12.6; /1 "Tell him" 12, operator 17, hang-up cut 9.6->16.5 (code) | n_ellen/share/0 4.7->8.6 | n_wolves/shot/1 "They're gone" 0.9->2.8, next 6.8 | r_diner 7.8->11.5, booth 17.6, kid 22 | g_emil, g_agnes 4.2->5.7
## Lines that need a cue moved in code
r_kid/stop/0 sleep ->13, "She's asleep" 15 | r_kid/stop/1 7.2->8.6 | g_holt/relieve helmet and walk after "You're relieved" (12, 13) | g_holt/take walk ->10.2 | g_sam/take lift 8.5, seat 11.3 | r_walker/drive/1 pats 7, departure 8 | r_voice/off click 5.6 | r_voice/tell/0 dial 13, cut 13.6 | r_diner/ask laughter 7.2 | n_headlights/shoot shot 0.4; /1 "Down!" 4.4; /3 "Get down!" 4.4
## Should
g_priya, g_gus, g_lucille first line 3.2; r_walker/truth 8.6->5.8, "Good" 3.3; r_walker/lie "No." 5.6; n_tooth/pull/1 3.4. n_boxes/eat/0 alone says the same twice. Narration in disguise: "It's morning" (n_boxes/eat/1), "It's four o'clock", "It's light" (n_window/still), "I only stopped to clear the windshield" (r_kid/stop/1). n_otherfire/go/1 "They gave us coffee" said in front of them. r_diner/coat end at 12. r_voice/turn/0 halve the silence.
## Works
Nobody given away as one over. Skipping, missing or long voice files, menu, fast clicks. r_walker, n_above/knock/0, n_meeting/strike, r_voice/feed, r_kid/pass.
