# Choices in the game code (wip/choices-matter 5cbb917; one reviewer, code only)
Compile: nothing found that Unreal should reject. Rules: no difference from engine.js found.
Must fix
1. "Show all" on the last page (SWRHud.cpp:1098) only sets Revealed and rebuilds: the scroll box starts at the top, about 1300 units above "What it came to", and OnEndingReveal is never called, so the harbour can stay black (WRCine.cpp:183) and the voice goes on. Call OnEndingReveal(Revealed) and StopVoice (null-checked), rebuild, then scroll to the road heading on the next tick.
2. The "remembered" line (SWRHud.cpp:572, 659) is easy to miss: 13 pt dim italic, 11.6 px at 720p, contrast 3.6:1 over snow, ignores the subtitle size. 16 + SubSize*2, ColText, thin amber left edge, line panel alpha 0.66 -> 0.80 (:681), shown 0.5 s before the first line.
Should fix
3. Run history says "Held the bridge, and stayed at Port Ansel": Travel sets Node to the goal before the Narrows (WRProfile.cpp:125; same in reference/profile.js:64). All 1,064 you_stayed endings in 6,000 runs. 4. Each new ending line rebuilds the scroll box at 0 and forces it to the end (SWRHud.cpp:368-376): keep the offset, scroll only if the player was at the end. 5. Last-page entries get 2.6 s for 99 characters at the median (205 at most); use about 1.5 s + 0.055 s per character, 4 to 10 s. 6. Deed and result look the same (:1061): deed bold, result indented and amber, "nothing came of it" dim.
Nice to have
7. "bond +2" in the status strip (:520) although docs say there is no meter. 8. The Log shows the reminder like narration (:281).
