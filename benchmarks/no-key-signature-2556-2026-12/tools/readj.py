"""2.556 r2: re-adjudicate + re-export a saved record (optionally only some pages), write the key verdicts and the written notes.
   OMR_* flags come from the environment (one process per arm).   python3 readj.py RECORD.json OUTDIR [--pages 4,5]
   The record's GATHER rows are STREAMED (observations and abstentions only; verdicts are re-decided, never read)."""
import sys, os, json, mmap, time, pathlib
sys.path.insert(0, os.getcwd())
from tools.omr.staged import lane_report as LR
from tools.omr.staged.review import rerun as RR
from tools.omr.staged import export as E


def stream(m, key):
    pos = m.find(b'"%s":[' % key) + len(key) + 4
    dec = json.JSONDecoder()
    n = m.size()
    while True:
        while m[pos:pos + 1] in (b',', b' ', b'\n'):
            pos += 1
        if m[pos:pos + 1] == b']':
            return
        W = 1 << 16
        while True:
            s = m[pos:pos + W].decode('utf-8', 'ignore')
            try:
                o, e = dec.raw_decode(s)
                break
            except json.JSONDecodeError:
                if pos + W >= n:
                    raise
                W *= 2
        pos += len(s[:e].encode('utf-8'))
        yield o


def main():
    rec_path, out = sys.argv[1], pathlib.Path(sys.argv[2])
    pages = None
    if '--pages' in sys.argv:
        pages = {int(x) for x in sys.argv[sys.argv.index('--pages') + 1].split(',')}
    out.mkdir(parents=True, exist_ok=True)
    t0 = time.time()
    fh = open(rec_path, 'rb')
    m = mmap.mmap(fh.fileno(), 0, access=mmap.ACCESS_READ)
    rec = {"observations": [], "abstentions": [], "verdicts": []}
    for kind in ("observations", "abstentions"):
        for o in stream(m, kind.encode()):
            pg = LR.page_of(o.get("subject"))
            if pages is None or pg is None or pg in pages:
                rec[kind].append(o)
    print("rows", len(rec["observations"]), len(rec["abstentions"]), "%.0fs" % (time.time() - t0), flush=True)
    boxes = LR.glyph_boxes(rec["observations"])
    arms = [("off", "0"), ("on", "1")] if "--both" in sys.argv else [(None, None)]
    for name, flag in arms:
        o = pathlib.Path(str(out) + "_" + name) if name else out
        o.mkdir(parents=True, exist_ok=True)
        if flag is not None:
            os.environ["OMR_KEY_OWN_SIGNS"] = flag
        run_arm(rec, boxes, o, t0)


def run_arm(rec, boxes, out, t0):
    log, _ = RR.rebuild_gather(rec)
    RR.run_stages(log)
    result = {"record": log.to_json(), "summary": log.summary()}
    print("adjudicated %.0fs" % (time.time() - t0), flush=True)
    keys = {}
    for v in result["record"]["verdicts"]:
        if v["quantity"] in ("key_signature", "system_key", "part_key", "key_change") and (v["subject"].startswith("staff/") or v["subject"].startswith("system/")):
            keys[v["subject"] + "|" + v["quantity"] + "|" + v["id"]] = [v["outcome"], v["value"], v["reason"], v.get("decider"), v.get("detail")]
    (out / "keys.json").write_text(json.dumps(keys, default=str))
    with LR.traced_export():
        xml, report = E.to_musicxml(result)
    (out / "file.musicxml").write_text(xml)
    sym = LR.parse_symbols(xml, boxes)
    hosts = [{k: h.get(k) for k in ("rg", "pitch", "kind", "page", "part", "measure", "onset", "cx", "cy")} for h in sym["hosts"]]
    (out / "hosts.json").write_text(json.dumps(hosts, default=str))
    (out / "stem.symbols.json").write_text(json.dumps(dict(hosts=sym["hosts"], loose=sym["loose"]), default=str))
    (out / "report.json").write_text(json.dumps({"bars_red": report.get("bars_written_red"), "notes_not_written": report.get("notes_not_written_total"),
                                                  "seconds": round(time.time() - t0)}, default=str))
    print("done %.0fs" % (time.time() - t0), flush=True)


main()
