# Hospital and Funeral recheck, wip/room-intros-2 9fc258f (preview and numbers)
Fixed: people in the Hospital, prints and snow shapes, Irene's hands. Light and haze numbers cut to 12-17% of before, needs an Unreal picture. Partly: wheelchair, wreckage.
Must fix
1. Funeral hand-over, scenes.json:1526: camera looks up to z 160; the casualty sits at 0.89-1.0 of the height, the panel starts at about 0.82. Look z about 70 (at 75: 0.61-0.93, at 60: 0.56-0.86), all heads stay in.
2. Funeral `name`, intro_funeral.json:22: first shot after the collapse has no casualty and no hole; one slab under 2% of the picture. m_hurt exists only from `ring` (:377) and Conrad stands on that spot before. Place m_hurt from `name`, Conrad short of them, broken beam and snow across the aisle, start on the hole, come down to Conrad.
Should fix
3. Hospital, intro_hospital.json:592: Mara and Toby lean over the bed, the next shot pans over the same place about 1.5 s later and they are gone. Let them step away or start further right.
4. Funeral, intro_funeral.json:371: Conrad leaves the door 1.9 s before "No. Stay with me". Hand on the door until the line ends.
5. Sam stands exactly in front of the black door in the opening pan. Chair 60 cm to the corner or dim light behind.
6. Agnes idles about 16 s in the corridor facing us (:593). Look at the tracks, then up at Toby's question.
