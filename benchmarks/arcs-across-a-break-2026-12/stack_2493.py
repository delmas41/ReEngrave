"""stack_2493.py plate page system out_prefix [per] [scale] -- case_2493 images of every staff of a line start, stacked (sheets of `per`)."""
import sys, subprocess, json, os
from PIL import Image
plate, page, system, outp = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4]
per = int(sys.argv[5]) if len(sys.argv) > 5 else 5
sc = sys.argv[6] if len(sys.argv) > 6 else "22"
rows = [r for r in json.load(open(__import__("os").environ.get("STARTS", "starts-%s.json" % plate))) if r["page"] == int(page) and r["system"] == int(system) and r.get("head") and r.get("hdr_x")]
ims = []
for r in rows:
    fn = "/private/tmp/claude-501/s/939606582134/scratchpad/r2493/case-%s-%s-%s-%d.png" % (plate, page, system, r["staff"])
    subprocess.run([sys.executable, "case_2493.py", plate, page, system, str(r["staff"]), fn, sc], check=True, capture_output=True, env=dict(os.environ))
    ims.append(Image.open(fn))
for i in range(0, len(ims), per):
    ch = ims[i:i + per]
    W = max(m.width for m in ch); H = sum(m.height + 6 for m in ch)
    s = Image.new("RGB", (W, H), (255, 255, 255)); y = 0
    for m in ch:
        s.paste(m, (0, y)); y += m.height + 6
    fn = "%s-%02d.png" % (outp, i // per); s.save(fn); print(fn, s.size)
