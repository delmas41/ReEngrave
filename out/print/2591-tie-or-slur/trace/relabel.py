exec(open('/private/tmp/claude-501/s/939606582134/scratchpad/l2591/load.py').read())
from tools.omr.staged import bar_truth as B
plate=sys.argv[1]
rows=json.load(open('%s/bnd_%s_off.json'%(S,plate)))
truth=B.load_truth(plate); tb={}
for (pl,pg),bars in truth.items():
    for b in bars: P=b['place']; tb[(pg,P['system'],P['staff'],P['cell'])]=b
def ev_at(c,t):
    b=tb.get(c); 
    if not b or t is None: return None
    ps=[];tied=[]
    for v in B.parse_bar(b['events']):
        for tt,e in zip(B.onsets(v),v):
            if abs(tt-t)<1e-6 and not e['rest']:
                for p in e['pitches']:
                    nm=B.pname(p['step'],p['octave'],p['alter']); ps.append(nm)
                    if B.ptied(p,e): tied.append(nm)
    mk=[(nm,tt) for tok,tt in B.parse_marks(b.get('marks') or '') for nm in B.canon([tok])]
    return dict(p=ps,tied=tied,ss=any(n=='slur-start' and tt is not None and abs(tt-t)<1e-6 for n,tt in mk),
                se=any(n=='slur-stop' and tt is not None and abs(tt-t)<1e-6 for n,tt in mk))
def ck(g): return tuple(int(x) for x in g.split('/')[1:5])
for r in rows:
    A=ev_at(ck(r['start']),r['onsets'][0]); Z=ev_at(ck(r['stop']),r['onsets'][1])
    lab='?'
    if A and Z:
        common=set(A['tied'])&set(Z['p'])
        tie_ok=bool(common); slur_ok=A['ss'] and Z['se']
        lab='tie' if tie_ok and not slur_ok else 'slur' if slur_ok and not tie_ok else 'both' if tie_ok and slur_ok else 'neither'
    r['label2']=lab; r['A']=A; r['Z']=Z
    print('%-7s %-5s %-18s %-4s %-14s pos %3s->%3s A %s Z %s'%(lab,r['label'],r['where'],r['status'][:4],str(r['kind'] or r['why'])[:14],r['pa'],r['pz'],A and (A['p'],A['tied'],A['ss']),Z and (Z['p'],Z['se'])))
json.dump(rows,open('%s/bnd_%s_off.json'%(S,plate),'w'),indent=1,default=str)
