"""2.384: which glyph keys the flag ON wrote differently from OFF (note vs rest vs absent) in the lane report's two exported files."""
import collections
import pathlib
import re

W = pathlib.Path(__file__).resolve().parent / "lane_report2" / "work"
for plate in ("litolff", "brahms"):
    d = {}
    for arm in ("off", "on"):
        x = (W / ("%s.%s.musicxml" % (plate, arm))).read_text()
        m = collections.defaultdict(list)
        for g in re.finditer(r'<note rg="([^"]*)"([^>]*)>(.*?)</note>', x, re.S):
            b = g.group(3)
            m[g.group(1)].append(("rest" if "<rest" in b else (re.search(r"<type>(\w+)</type>", b) or [0, "?"])[1]) + ("(blue)" if "color=" in g.group(2) else ""))
        d[arm] = m
    for k in sorted(set(d["off"]) | set(d["on"])):
        if d["off"].get(k) != d["on"].get(k):
            print(plate, k, "OFF", d["off"].get(k), "-> ON", d["on"].get(k))
