import trace as T, json, collections, statistics, re
A=T.load_arm('third2-litolff')
off_by_rg, off_by_cell = A['off']
rg2sub = {rg:rg for rg in off_by_rg}
def qv(n): return {"whole":4.0,"half":2.0,"quarter":1.0,"eighth":0.5,"16th":0.25}.get(n["type"],0)*(1.5 if n["dots"]==1 else 1)
groups=collections.defaultdict(list)
heads_total=collections.Counter(); misses=[]
for cell,tb in T.TH.items():
    for h in tb['heads']:
        kind=('whole' if h['q']>=4 else 'half' if h['q']==2 else 'black(<=quarter)')
        role = ('stacked-'+h['role']) if h['stacked'] else ('other chord' if len(h['chord'])>1 else 'single')
        # written match at name+beat in OFF
        m=[n for n in off_by_cell.get(cell,[]) if n['name']==h['name'] and abs(n['t']-h['t'])<1e-6]
        key=(kind, role if kind=='half' else 'any')
        heads_total[key]+=1
        if m:
            n=m[0]; sub=n['rg']
            cs=T.centers(A['ink'].get(sub))
            mn=min([c for c in cs.values() if c is not None], default=None)
            rec=dict(sub=sub,min=mn,raw=cs['ink_raw'],written_q=qv(n),flag=n['flag'],truth_q=h['q'],name=h['name'],bar=h['bar'],staff=h['staff_name'])
            groups[key].append(rec)
            if h['q']==2.0 and abs(qv(n)-2.0)>1e-6: misses.append(dict(kind='written as '+n['type'],cell=cell,**rec))
        else:
            if h['q']==2.0: misses.append(dict(kind='no note at that pitch+beat',cell=cell,name=h['name'],bar=h['bar'],staff=h['staff_name'],role=role,truth_q=h['q']))
def q4(xs):
    xs=sorted(xs); n=len(xs)
    if not xs: return None
    f=lambda p: xs[min(n-1,int(p*(n-1)+0.5))]
    return dict(n=n,min=round(xs[0],2),q1=round(f(.25),2),med=round(f(.5),2),q3=round(f(.75),2),max=round(xs[-1],2),over75=sum(x>0.75 for x in xs))
print("TRUTH HEADS (p2+p3):",dict(heads_total))
print("\nITEM 2: min over the three rasters of the centre window, heads Sean confirms AND the file wrote at the right pitch+beat (production OFF arm of the clean third2 run)")
for k in sorted(groups):
    xs=[r['min'] for r in groups[k] if r['min'] is not None]
    print(' ',k,'written',len(groups[k]),'with ink row',len(xs),q4(xs))
print("\n  same, RAW raster only:")
for k in sorted(groups):
    xs=[r['raw'] for r in groups[k] if r['raw'] is not None]
    print(' ',k,q4(xs))
json.dump(dict(groups={str(k):v for k,v in groups.items()},misses=[{**m,'cell':list(m['cell'])} for m in misses]),open('item23.json','w'),indent=1)
print("\nITEM 3 candidates: truth half notes the OFF file did not write as a half:",len(misses))

print()
rows=[]
for m in misses:
    cell=tuple(m['cell']); name=m['name']
    if m['kind'].startswith('written'):
        subj=m['sub']; vs=A['ver'].get(subj,[]); cand=[subj]
    else:
        # glyphs in this cell with a decided pitch of that letter and not written by the OFF file
        written=set(n['rg'] for n in off_by_cell.get(cell,[]))
        cand=[]
        for s,vs_ in A['ver'].items():
            if T.cell_of(s)!=cell or s in written: continue
            ps=[str(v['value']) for v in vs_ if v['quantity']=='pitch' and v['outcome']=='decided']
            if any(T.letter(p)==T.letter(name) for p in ps): cand.append(s)
    info=[]
    for s in cand:
        vs=A['ver'][s]
        durs=[v for v in vs if v['quantity']=='duration']
        d=durs[-1] if durs else None
        hi=((d or {}).get('detail') or {}).get('head_ink') or {}
        cs=T.centers(A['ink'].get(s))
        info.append(dict(glyph=s,dur_outcome=d and d['outcome'],dur_reason=d and d['reason'],dur_value=(d['value'] or {}).get('written') if d and isinstance(d.get('value'),dict) else None,
                         head_ink=hi.get('value'),ink_centers=[None if c is None else round(c,2) for c in cs.values()],ink_reading=T.reading(cs),
                         box=(A['box'].get(s) or {}).get('value',[None])[0]))
    rows.append(dict(truth=f"{m['staff']} bar {m['bar']} {name}",cell=list(cell),kind=m['kind'],role=m.get('role'),cands=info))
json.dump(rows,open('item3.json','w'),indent=1)
c=collections.Counter()
for r in rows:
    key=r['kind'] if r['kind'].startswith('written') else 'unwritten'
    if r['cands']:
        c1=r['cands'][0]; c[(key, c1['dur_outcome'], c1['dur_reason'], c1['ink_reading'], c1['head_ink'])]+=1
    else: c[(key,'no glyph found','','','')]+=1
for k,v in sorted(c.items(), key=lambda x:-x[1]): print(v,k)
