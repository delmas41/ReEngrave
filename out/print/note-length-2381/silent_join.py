"""2.381: join the 'no stem by ink' classification (silent/*.json) with each head's fate on main (main/*.json page_heads): kept heads only.
    python3 out/print/note-length-2381/silent_join.py [--list CLS FATEGROUP]"""
import collections
import json
import pathlib
import sys

HERE = pathlib.Path(__file__).parent
VALUE = {"duration_narrowed", "chord_value_undecided", "duration_abstained"}


def fate_group(f, rest):
    if f in ("written", "written_relocated"):
        return "written_rest" if rest else "written_note"
    if f in VALUE:
        return "value_undecided"
    return "other:" + str(f)


def fam(ink):
    fams = sorted({i["fam"] or i["kind"] for i in ink if i["k"] != "short_upright" or True})
    return "+".join(fams)


def main(want=None):
    cnt = collections.Counter()
    lists = collections.defaultdict(list)
    for f in sorted((HERE / "silent2").glob("*.json")):
        plate, pg = f.stem.split("-p")
        main_ = json.loads((HERE / "main" / f.name).read_text())
        ph = main_.get("page_heads") or {}
        seen = set()
        for c in json.loads(f.read_text()):
            for g in c["glyphs"]:
                if g in seen or g not in ph:
                    continue
                seen.add(g)
                h = ph[g]
                if not (h.get("nn") and h["nn"][2] is False):
                    continue                                   # a refused box is not a head
                w = [t for t in (main_.get("targets") or []) if t["glyph"] == g]
                fg = fate_group(h["fate"], False)
                own = [i for i in c["ink"] if i["k"] == c["cls"]]
                sub = c["cls"]
                if own and c["cls"] in ("short_upright", "cut_far_end", "tall_stroke"):
                    owned = sorted({i["fam"] for i in own if i["kind"] == "owned"})
                    if owned and all(i["kind"] == "owned" for i in own):
                        sub += "/owned_by:" + "+".join(owned)
                    elif any(i["kind"] == "blob" for i in own):
                        sub += "/blob"
                key = (plate, c["state"] + ("/stemless" if c["stemless"] else ""), sub, fg)
                cnt[key] += 1
                lists[(sub, fg)].append((plate, g, h["box"], own[:3]))
    for k, n in sorted(cnt.items(), key=lambda t: (-t[1])):
        print("%3d  %s" % (n, "  ".join(k)))
    if want:
        for it in lists.get(tuple(want), []):
            print(json.dumps(it))


if __name__ == "__main__":
    a = sys.argv[1:]
    main(a[1:3] if a and a[0] == "--list" else None)
