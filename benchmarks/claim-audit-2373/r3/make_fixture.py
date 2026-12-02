"""2.373 r3: cut the real rows the gate reads for Sean's judged marks out of the 2026-12-01 measure's ON gathers into ONE test fixture:
per glyph, its page ink (`Q.GLYPH_STROKES` detail `page_ink`), its notehead verdict reason in the ON arm, Sean's answer, and every `Q.CLAIMED_AREA`
row on its page that names one of its page strokes or whose area holds one of them wholly (what `ink_owner.ask` sees). Read-only on the raw folder.
    make_fixture.py OUT.json"""
import json
import sys

W = '/Users/seanjohnson/Desktop/ReEngrave-measure-raw-1201/out-2.373/work/'
man = json.load(open('out/print/claimed-ink/gate_removes_24.manifest.json'))['tiles']
ans = json.load(open('out/print/claimed-ink/answers_gate_removes.json'))['answers']
key2 = json.load(open('out/print/claimed-ink/gate_removes_r2_9_key.json'))
ans2 = json.load(open('out/print/claimed-ink/answers_gate_removes_r2_9.json'))
ans2 = ans2.get('answers', ans2)
out = {"source": "ReEngrave-measure-raw-1201/out-2.373/work/<plate>.on.gathered.record.json (lane-2.373 r2 tree, both flags on)", "marks": {}}
for plate in ('litolff', 'brahms'):
    want = {}
    for t in man:
        if t['plate'] == plate:
            want[t['glyph']] = ('sheet 2026-11-30 tile %s' % t['tile'], ans.get(str(t['tile'])))
    for t in key2:
        if t['plate'] == plate:
            want[t['glyph']] = ('sheet 2026-12-01 r2 tile %s' % t['tile'], ans2.get(str(t['tile'])))
    rec = json.load(open(W + '%s.on.gathered.record.json' % plate))
    rec = rec.get('record', rec)
    pink, claims = {}, {}
    for r in rec['observations']:
        d = r.get('detail') or {}
        if r.get('subject') in want and r.get('quantity') == 'glyph_strokes' and d.get('page_ink') is not None:
            pink[r['subject']] = d['page_ink']
        if r.get('quantity') == 'claimed_area':
            claims.setdefault(str(r['subject']).split('/')[1], []).append(r)
    mini = json.load(open(W + '%s.on.mini-record.json' % plate))
    reason = {v['subject']: v.get('reason') for v in mini['verdicts']
              if v.get('subject') in want and v.get('quantity') in ('notehead_is_not_a_notehead', 'rest_is_not_a_rest')}
    for k, (tile, a) in want.items():
        if k not in pink:
            continue
        pi = pink[k]
        under = {int(e[0]) for e in pi}
        ext = {int(e[0]): e[3:7] for e in pi if len(e) >= 7}
        rows = []
        for r in claims.get(k.split('/')[1], []):
            d = r.get('detail') or {}
            ps = {int(x[0] if isinstance(x, list) else x) for x in d.get('page_strokes') or ()}
            hit = bool(ps & under)
            v = r.get('value')
            if not hit and not d.get('page_strokes') and isinstance(v, list) and len(v) == 4 and all(isinstance(t, (int, float)) for t in v):
                x0, y0, x1, y1 = v
                hit = any(x0 - 1 <= b[0] and b[2] <= x1 + 1 and y0 - 1 <= b[1] and b[3] <= y1 + 1 for b in ext.values())
            if hit:
                dd = {kk: d.get(kk) for kk in ('owner', 'unit', 'standing', 'source', 'page_strokes', 'members', 'how') if kk in d}
                rows.append({"id": r['id'], "subject": r['subject'], "value": v, "detail": dd})
        out["marks"][k] = {"plate": plate, "tile": tile, "sean": a, "on_reason": reason.get(k), "page_ink": pi, "claims": rows}
json.dump(out, open(sys.argv[1], 'w'), indent=1)
print(len(out["marks"]), 'marks')
