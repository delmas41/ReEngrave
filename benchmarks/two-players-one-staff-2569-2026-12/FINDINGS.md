# 2.569 — two players on one staff: where the second player's line goes (STAGED ADJUDICATE / EXPORT; trace only, nothing built)

Filed by the manager from the lane's report (Opus, 2026-12-16). Scripts, groups.json, KEY.txt and sheets: `origin/lane-2.569` f2277df37.

Cause. The second player is not lost at reading: the export parts two wind players only where both sound a head at one beat (2.519 columns,
2.90 up/down pairs); a note one player plays while the other rests or holds goes to line 1 whatever its stem says. That line overfills, the
bar is "not placeable in time", and the export writes the bar as ONE line; every note after the first divergence then stands at a wrong beat.
ADJUDICATE's own rule 1 needs the same shared beat, so where the players never meet with opposite stems Q.VOICES abstains
(`no_voice_convention_fits`). Where one line cannot be timed (a missing rest, an undecided direction), both players are fused (2.90) --
"cannot tell" for one line became "one line" for both.
Process lesson. Every two-player rule we built was written for the beat both players share; trace the case where one player is alone
before trusting a voice rule, and a fallback must never fold a line that was right into the other player's.

Inputs (read-only): the 2.563 page slices (Litolff night p1-3, Brahms night p0-1) re-exported by trace_export.py with the voice-layout
decisions logged per bar (both byte-identical to the written files); Sean's bar truth (Litolff p2, p3; Brahms p1); 2.563 ledger; night
records 20261216 streamed once each (movement.py) with rank/*.tag-all.musicxml as the written files (Brahms identical to the page
export on p1; Litolff 672/738 bars identical on p2-3).

Population (players.py). Two players = his bar has `||` (64 wind bars, 6 string); TOGETHER = one voice of chords on a wind staff (145
bars), read per page-facts 2026-12-14 as upper note player 1, lower player 2, a single note or rest both players'.
Per mark right (wind):        ONE 276/278 | TWO p1 130/184, p2 82/153 (+18 rests shared, written once) | TOGETHER p1 200/258, p2 144/258 (+59 shared)

First stage, player 2 marks not right (first_stage.py): not lost -- 77 shared rest written once, 44 both right but one chord (layout);
ADJUDICATE could not part them (no shared beat with opposite stems) then one line 11; EXPORT same-rhythm / one-player-silent bar written
one line (rest lost or extra, three heads in a column, dropped head) 18; EXPORT undid a record that had the players apart 4; GATHER 21;
pitch 10 (not a two-player cause).

Groups (groups.py; "line damage" = wrong beat / wrong length / other line / kept mark not written):
  G1b different rhythms inside the bar     11 bars, line damage 5 bars / 22 marks (p2 14)
  G2  same rhythm, own stems               9 bars, 5 / 19
  G1a one player rests the whole bar       22 bars, 2 / 8
  G3  unison                               22 bars, 1 / 2
  G4  chords on one stem, same rhythm      145 bars, 8 / 18
Test against the bars written right (all two-player wind bars): players at different beats AND written as one line: damaged 4, right 0;
at different beats, two lines: damaged 1, right 6; same beats, one line: 11 / 38; same beats, two lines: 5 / 144. Holds: the one-line
write, not the page feature. G4 one stem: shared by 117/137 right bars -- not a cause. G1a: the silent player's whole rest written in the
playing line where Q.VOICES said one_voice (2 bars); 17/20 right bars had one_voice_plus_displaced_whole_rest.

Movements (movement.py; wind/brass bars, record directions; no truth):
  Litolff 1917 bars: players at different beats with up and down stems 43 (one line 14: red 11, blue 2, plain 1; two lines 29)
  Brahms  2681 bars: 416 (one line 190: plain 128, blue 16, red 46; two lines 226)
  One stem shared: Litolff 992, Brahms 1305 (one line 212 / 312).
On his page every bar of that kind written as one line was wrong, plain ones included (Clarinet 10): the 128 plain Brahms bars MAY be
hidden wrong-beat bars. Unverified: no truth there.

Proposal (not built). "On a wind or brass staff of two players a note belongs to the player its stem points to -- up the upper, down the
lower -- also where the other player rests or holds at that beat; a bar whose two lines do not both add up is written as two lines and
marked, never folded into one." Never: strings/timpani/harp/piano, an unread direction, an unknown instrument; never invent a rest.
Owners: page-facts 2026-11-14 (upper head the up stem), 2026-12-14 (wind notes together are voices), 2026-12-15 (each voice adds up on
its own). Fact exists at ADJUDICATE (Q.STEM_DIRECTION); change sits in adjudicate_voices rule 1 and export _wind_column_streams /
_settle_divisi_pairs. Must not touch the string reprint (2.449), unison (2.175), the shared whole rest. Question for Sean (page-facts
2026-11-19 makes a single note in a two-voice bar a unison): "On a wind staff with two players, when one note stands at a beat with its
stem down and the other player's rest is printed at that beat, is it always the lower player's note alone?"

Prior work: 2.519 (ON) parts columns only, lone notes to line 1, untags when not placeable (4/5 damaged G1b bars, 3/5 G2); 2.90 fuses on
unequal time or an undecided direction; 2.439 same family, not the lone-note case; 2.562 / OMR_TIED_NOTES_ONE_VOICE not in this tree.

Sheets: out/print/2569/sheet1..4.png by group, sheet5_right.png contrast, KEY.txt. Reader's own boxes (green written,
orange refused/held), red tick at each mark not right.
Not run: gather, OCR, pytest, project-loader record loads.
