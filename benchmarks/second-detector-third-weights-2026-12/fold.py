import trace as T, json, re, collections
import xml.etree.ElementTree as ET
out={}
for arm in ('oct','third2-litolff'):
    A=T.load_arm(arm)
    sh={o['subject']:o for o in A['sh']}
    root=ET.fromstring(open(T.SP+'/'+arm+'/work/litolff.on.musicxml').read())
    rows=[]
    for el in root.iter('note'):
        for on in el.iter('other-notation'):
            t=on.text or ''
            if not t.startswith('reengrave:guessed'): continue
            try: j=json.loads(t[len('reengrave:guessed'):].strip())
            except Exception: continue
            srcs=[c.get('source') for c in j.get('candidates',[])]
            hit=[s for s in srcs if s in sh]
            if not hit: continue
            c=T.bt.cell_of_rg(el.get('rg'))
            tb=T.TH.get(c)
            p=el.find('pitch'); wn=T.bt.pname(p.findtext('step'),int(p.findtext('octave')),int(float(p.findtext('alter') or 0)))
            truth=[h['name'] for h in tb['heads']] if tb else None
            rows.append(dict(note_rg=el.get('rg'),rule=j.get('rule'),quantity=j.get('quantity'),chosen=(j.get('chosen') or {}).get('value'),written=wn,
                 second_hits=[(s,sh[s]['detail']['relation']) for s in hit],cands=[(c_.get('source'),c_.get('value'),round(c_.get('support') or 0,3)) for c_ in j.get('candidates',[])],
                 truth_bar=truth, cell=c))
    out[arm]=rows
    print('==',arm,len(rows),collections.Counter((r['rule'],r['quantity']) for r in rows))
    for r in rows: print('  ',r['note_rg'][-12:],r['rule'],'chosen',r['chosen'],'cands',r['cands'],'second:',[(s[-10:],rel) for s,rel in r['second_hits']],'truth',r['truth_bar'])
json.dump(out,open('fold.json','w'),indent=1,default=str)
