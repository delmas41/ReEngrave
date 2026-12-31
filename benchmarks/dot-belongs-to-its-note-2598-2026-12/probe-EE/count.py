"""Probe EE: every dotted note/rest in Sean's answered bars vs what a saved export writes. usage: python3 probeEE_count.py [-v] spec... where spec = plate:pages:file"""
import sys, json, pathlib, collections, math, pickle
from tools.omr.staged import bar_truth as BT
BT.EDITION_OF['litolff-fullsize']='imslp575951'; BT.PLATE_OF_EDITION['imslp575951']='litolff-fullsize'
def dots(q):
    if q in (None,''): return None
    q=float(q)
    for n,base in ((0,1.0),(1,1.5),(2,1.75)):
        x=math.log2(q/base) if q>0 else 0.5
        if abs(x-round(x))<1e-3: return n
    return None
rows=[]; 
for spec in [a for a in sys.argv[1:] if a!='-v']:
    plate,pages,f=spec.split(':',2)
    pg=[int(p) for p in pages.split(',')]
    rec=BT.sibling_record(f)
    res=BT.score_file(pathlib.Path(f).read_text(), plate, pg, record=rec)
    print('#',plate,pg,'covered',res['covered'],'paired_by',res['paired_by'],f)
    by=collections.defaultdict(dict)
    for it in res['items']:
        k=(plate,it['page'],it['system'],it['staff'],it['cell'],it['sub'])
        by[k][it['kind']]=it
    for k,d in by.items():
        tq=gq=None; kind=None; state=None
        if 'rest' in d:
            i=d['rest']; kind='rest'; tq=i.get('q'); 
            if i['got']=='': gq=None; state='unread'
            elif i['truth']=='a rest' and '+' in str(i['got']) or str(i['got'])[:1] in 'ABCDEFG': gq=None; state='note there'
            else:
                try: tq=float(i['truth'])
                except ValueError: tq=i.get('q')
                try: gq=float(i['got']); state='w'
                except ValueError: gq=None; state='whole bar written'
        elif 'value' in d:
            i=d['value']; kind='note'; tq=float(i['truth'])
            if i['got']=='': state='unread'
            else: gq=float(i['got']); state='w'
        elif 'extra' in d:
            i=d['extra']; kind='rest' if i['got']=='rest' else 'note'; gq=i.get('wq'); tq=None; state='extra'
        else: continue
        src=d.get('rest') or d.get('value') or d.get('extra')
        td=dots(tq) if tq is not None else None; gd=dots(gq) if gq is not None else None
        if not (td or gd): continue
        if td and state=='w' and gq==tq: cls='right'
        elif td and state=='w' and gd==0 and abs(gq*1.5**1-tq)<1e-3: cls='lost-dot-only'
        elif td and state=='w' and gd==0: cls='dot lost+other value'
        elif td and state=='w': cls='dotted, other value'
        elif td: cls='not written (%s)'%state
        elif state=='extra': cls='invented on extra mark'
        elif gd and td==0 and abs(tq*1.5-gq)<1e-3: cls='invented dot only'
        elif gd: cls='invented dot+other value'
        else: continue
        rows.append(dict(plate=plate,page=k[1],system=k[2],staff=k[3],cell=k[4],sub=k[5],kind=kind,cls=cls,tq=tq,gq=gq,flag=src.get('flag'),where=src['where'],via=src.get('via'),hang=src.get('hang'),file=f))
c=collections.Counter((r['plate'],r['kind'],r['cls']) for r in rows)
for k,v in sorted(c.items()): print(k,v)
json.dump(rows,open('/private/tmp/claude-501/s/856574397030/scratchpad/probeEE_rows.json','w'),default=str)
if '-v' in sys.argv:
    for r in rows:
        if r['cls']!='right': print(r['plate'][:3],r['page'],r['system'],r['staff'],r['cell'],r['kind'],r['cls'],r['where'],r['sub'],r['tq'],r['gq'],r['flag'],r['via'] or '')
