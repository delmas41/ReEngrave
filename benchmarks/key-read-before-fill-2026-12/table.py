import json,collections,sys
plate=sys.argv[1]
d=json.load(open('%s_key.json'%plate))
J=[h for h in json.load(open('../c/joined_%s.json'%plate)) if h['kind']=='note' and h['rule']=='fill_part_key']
notes=collections.Counter('staff/'+'/'.join(h['rg'].split('/')[1:4]) for h in J)
V=collections.defaultdict(list)
for v in d['verdicts']: V[(v['subject'],v['quantity'])].append(v)
ko={}
mk=collections.defaultdict(list)
for o in d['observations']:
    if o['quantity']=='claimed_area' and (o.get('detail') or {}).get('key_object'): ko[o['subject']]=o['detail']
    if o['quantity']=='keysig_marker': mk[o['subject']].append(o)
abst=[v for v in d['verdicts'] if v['quantity']=='key_signature' and v['outcome']=='abstained']
rows=[]
for v in abst:
    s=v['subject']; dt=v.get('detail') or {}
    clef=(V.get((s,'clef')) or [{}])[0].get('value')
    inf=[x for x in V[(s,'key_signature')] if x['outcome']=='decided']
    k=ko.get(s,{}).get('key_object') or {}
    rows.append((notes.get(s,0),s,v['reason'],clef,[x['value'] for x in inf],
      {kk:dt.get(kk) for kk in ('written_fifths','expected_fifths','concert_fifths','read_by','keysig_marker_ink','keysig_marker_classes','tier','part_instrument','instrument','system_tally','slots_why','fit_fifths','template_fifths','header_ink_refused','fits','keysig_marker_state') if dt.get(kk) is not None},
      {kk:k.get(kk) for kk in ('own_slots','system_count','more_than_system')}, [ (p.get('shape'),p.get('step')) for p in k.get('read_pieces') or []],
      sorted((m['value'],round(m['detail'].get('x',0)),m['detail'].get('step')) for m in mk[s])))
rows.sort(key=lambda r:-r[0])
for r in rows: print(r)
print('notes on abstained:',sum(r[0] for r in rows),'of',len(J), 'staff-lines with notes not abstained:',[s for s in notes if s not in {r[1] for r in rows}])
