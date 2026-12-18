import gzip, json, os, sys
sys.path.insert(0, '.')
from tools.omr.staged import adjudicate
from tools.omr.staged.record import Q, Subject
from tools.omr.staged.review import rerun as RR
f, env, *gl = sys.argv[1:]
rows = json.load(gzip.open(f, 'rt'))
os.environ["OMR_SURYA_KEEP_ALIVE"] = "0"
os.environ["OMR_DOT_NEVER_ANOTHER_MARKS_INK"] = env
if os.environ.get("WAKE"):
    from tools.omr.staged.adjudicators import aug_dot_join as J
    J.mark_head_compatible = lambda a, b: True
log, _ = RR.rebuild_gather(rows)
adjudicate.run(log)
if gl == ['ALL']:
    gl = sorted({o['subject'] for o in rows['observations'] if o['quantity']=='glyph_box' and o['subject'].startswith(os.environ['CELL'])}, key=lambda k:int(k.split('/')[-1]))
for g in gl:
    v = log.verdict(Q.DURATION, Subject.from_key(g))
    print(env, g, v.outcome if v else None, (v.value or {}).get('dots') if v and isinstance(v.value, dict) else None, v.reason if v else None,
          json.dumps((v.detail or {}).get('dots_refused_another_marks_ink'))[:400] if v else None)
