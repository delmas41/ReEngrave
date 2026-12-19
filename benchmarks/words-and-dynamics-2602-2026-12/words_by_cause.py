"""2.602 r1: every not-right word of his nine truth pages (and every word of ours where he has none), filed by the step that first lost it.
The filing is the study's own, from the joined lean reads + Probe W's text-reader rerun + a look at the crops (look_words1/2.png in the scratch dir).
argv[1] = scratch dir with joined.json. Prints the table by group and publisher."""
import json, sys, collections
NOT_A_WORD = ("accent", "ten", "trill-line-start", "trill-line-stop", "fermata2", "free-time")
# (plate, page, where, truth) -> group; anything not listed is computed below
BY_LOOK = {
 # near miss: the reader saw the word, the strings it returned were refused by the lexicon (or a later gate)
 ("litolff", 2, "Trumpets bar 18", "cresc."): "A read nearly, refused",
 ("litolff", 2, "Cello & Bass bar 18", "basso"): "A read nearly, refused",
 ("litolff", 2, "Cello & Bass bar 18", "cresc."): "A read nearly, refused",
 ("litolff", 2, "Violin I bar 34", "cresc."): "A read nearly, refused",
 ("litolff", 8, "Flute bar 217", "sempre-piu"): "A read nearly, refused",
 ("litolff", 8, "Oboe bar 217", "sempre-piu"): "A read nearly, refused",
 ("litolff", 8, "Clarinet bar 217", "sempre-piu"): "A read nearly, refused",
 ("litolff", 8, "Bassoon bar 217", "sempre-piu"): "A read nearly, refused",
 ("litolff", 8, "Cello bar 210", "dim."): "A read nearly, refused",
 ("litolff", 10, "Bassoon bar 274", "cresc."): "A read nearly, refused",
 ("brahms", 4, "Cello bar 63", "piu-f"): "A read nearly, refused",
 # never shown to the reader
 ("litolff", 4, "Cello bar 98", "bassi"): "B never shown to the reader",
 ("litolff", 6, "Contrabass bar 145", "pizz"): "B never shown to the reader",
 ("litolff", 6, "Flute bar 167", "cresc."): "B never shown to the reader",
 ("litolff", 9, "Viola bar 254", "pizz"): "B never shown to the reader",
 ("litolff", 9, "Cello bar 268", "arco"): "B never shown to the reader",
 ("litolff", 3, "Horns bar 59", "a2"): "B never shown to the reader",
 ("brahms", 4, "Flute bar 73", "a2"): "B never shown to the reader",
 ("brahms", 4, "Oboe bar 78", "a2"): "B never shown to the reader",
 ("brahms", 4, "Violin bar 73", "cresc."): "B never shown to the reader",
 ("brahms", 1, "Cello bar 11", "espr"): "B never shown to the reader",
 ("brahms", 1, "Oboe bar 13", "1"): "B never shown to the reader (player number: no reader)",
 ("brahms", 1, "Flute bar 17", "1"): "B never shown to the reader (player number: no reader)",
 ("brahms", 1, "Oboe bar 15", "1"): "B never shown to the reader (player number: no reader)",
 ("brahms", 1, "Bassoon bar 15", "1"): "B never shown to the reader (player number: no reader)",
 # shown, nothing usable returned
 ("brahms", 4, "Viola bar 59", "pesante"): "C shown, nothing returned",
 ("brahms", 4, "Flute bar 75", "a2"): "C shown, nothing returned",
 ("litolff", 4, "Clarinet bar 83", "cresc."): "C shown, cut at the barline ('cre')",
 # read as another word
 ("litolff", 8, "Violin bar 218", "sempre-piu"): "D read as another word (a note read as 'A')",
 ("brahms", 1, "Violin bar 9", "pizz"): "D read as another word (a note read as 'A')",
 # read right, filed on another staff
 ("litolff", 4, "Contrabass bar 83", "basso"): "E read right, filed on the staff above",
 ("litolff", 6, "Cello bar 145", "vcl"): "E read right, filed on the staff above",
 ("litolff", 6, "Contrabass bar 145", "basso"): "E read right, filed on the staff above",
 ("litolff", 6, "Cello bar 158", "vcl"): "E read right, filed on the staff above",
 ("litolff", 6, "Contrabass bar 158", "basso"): "E read right, filed on the staff above",
 ("litolff", 8, "Violin bar 218", "sempre-piu#2"): "A read nearly, refused",
}
EXTRA = {
 ("litolff", 4, "Viola bar 83"): "E read right, filed on the staff above",
 ("litolff", 4, "Cello bar 83"): "E read right, filed on the staff above",
 ("brahms", 4, "Timpani bar 59"): "E read right, filed on the staff above",
 ("brahms", 1, "Flute bar 9"): "F invented: a copy of 'A PIZZ.' onto a wind staff",
 ("brahms", 1, "Oboe bar 9"): "F invented: a copy of 'A PIZZ.' onto a wind staff",
}
def fold(s): return "".join(c for c in (s or "").lower().replace("ù", "u").replace("é", "e") if c.isalnum())
d = json.load(open(sys.argv[1] + "/joined.json"))
T = collections.Counter(); seen2 = collections.Counter()
for i in d:
    if i["kind"] != "mark:word" or i["verdict"] == "right": continue
    p = i["plate"]
    if i["sub"].startswith("extra"):
        g = EXTRA.get((p, i["page"], i["where"]), "F invented: 'faster' read from an f and its notes, echoed down the system" if i["got"] == "faster" else "?")
        T[(g, p, "ours")] += 1; continue
    t, got = i["truth"], i["got"] or ""
    if t in NOT_A_WORD: g = "Z not a word (a mark the truth files under words)"
    elif got and (fold(got) == fold(t) or fold(t).startswith(fold(got)) and t in ("piu-f", "cresc.") or t == "below:bassi"): g = "Y same word, spelled otherwise by the truth or the scorer"
    else:
        k = (p, i["page"], i["where"], t)
        seen2[k] += 1
        if seen2[k] == 2: k = (p, i["page"], i["where"], t + "#2")
        g = BY_LOOK.get(k, "?")
        if g == "?" and i["where"] in ("Viola bar 218", "Cello bar 218"): g = "Y same word, spelled otherwise by the truth or the scorer"
    T[(g, p, "his")] += 1
    if g == "?": print("UNFILED", p, i["page"], i["where"], t, got)
for g in sorted({k[0] for k in T}):
    print("%-75s Breitkopf %2d / Litolff %2d" % (g, T[(g, "brahms", "his")] + T[(g, "brahms", "ours")], T[(g, "litolff", "his")] + T[(g, "litolff", "ours")]))
