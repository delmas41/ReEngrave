# 2.489 -- tremolo slashes still not written on Litolff p2 + p3: STOPPED AT THE TRACE (no cause reaches 10)

Lane lane-2.489 (Sonnet), base main 93826dfa0. Scratch scripts here are scratchpad-only controls (slash_score.py = bar_truth with the written `<tremolo>` read;
replay_finder.py = the page finder replayed on the master cell map, control: reproduces the record's 6 + 9 claims box for box).

CAUSE / LESSON. The brief's "0 right, 32 unread" is the SCORER's blindness: `bar_truth.written_events` hard-codes `trem=False`, so slash right is 0 on any file.
Read `<tremolo>` and the night export and main's re-adjudication agree: 17 of 32 slashed notes right (14 of the 20 printed stems carry a `<tremolo>`), 15 notes unread.
(The night file already held `<tremolo>`: 102 on Litolff, 200 on Brahms.) The scorer needs `<tremolo>` read (not this lane's file).

20 slashed stems on Sean's two pages (14 + 18 half-note notes). 6 stems lose their slash with the note right; the rest of the 15 unread notes are chord
members never written or written at the wrong pitch (other lanes). No first-loss cause holds more than 2 stems.

| first loss (replayed finder / binder) | stems | print |
| one_sided: short side reaches 5 px = 0.317 sp, cut 0.35 (p2 vla 47, p3 cello 54) | 2 | real slashes (ours) |
| one_sided: left reach 0.127, ink fused on the left (p3 vla 54) | 1 | real |
| finder angle 2.4: slash fused with the `ff` tail (p3 timp 52) | 1 | real |
| finder read it, refused `encloses_paper` 0.105 sp2 vs cut 0.10 (p3 vla 55) | 1 | real |
| claimed, binder `count_not_told`: the `ff` tail stroke at the stem top (p3 cello 52) | 1 | real |
Right controls: claimed with both reaches >= 0.38 sp, angle 13-31, thickness ratio >= 2.66. Lowering the reach cut to 0.30 gains the two 0.317 stems and one FALSE claim
(a black notehead, p2 system 0 [1003,1505,1033,1527]).
Brahms p1 (night export, not re-adjudicated): 2 slashed bars, 1 right, 1 unread (timpani bar 21).
Crops: out/print/2489/sheet_traced.png, sheet_missing.png (ours, NOT CHECKED by Sean).
