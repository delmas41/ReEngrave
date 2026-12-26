import json, collections
d = json.load(open('/private/tmp/claude-501/s/939606582134/scratchpad/probe-BI/nov.record.json'))['record']
VQ = {"page_arc_binding", "half_note_head_place", "notehead_position", "notehead_is_not_a_notehead", "arc_kind", "tie_pair", "pitch"}
OQ = {"page_arc", "notehead_staff_position_ink", "notehead_staff_position", "mark_group", "staff_lines", "page_size"}
slim = lambda x: {k: v for k, v in x.items() if k not in ("evidence", "considered", "supports")}
obs = [slim(o) for o in d['observations'] if o['quantity'] in OQ or (o['quantity'] == 'glyph_box' and str((o.get('detail') or {}).get('category') or o['value'][0]).startswith('notehead'))]
vs = [slim(v) for v in d['verdicts'] if v['quantity'] in VQ]
print(collections.Counter(o['quantity'] for o in obs), collections.Counter(v['quantity'] for v in vs))
json.dump(dict(verdicts=vs, observations=obs), open('nov.facts.json', 'w'), default=str)
