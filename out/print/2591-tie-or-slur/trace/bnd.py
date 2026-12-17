"""2.591 boundary: every page arc bound at both ends whose two heads read ONE step apart; what Sean's truth says it is; candidate features."""
exec(open('/private/tmp/claude-501/s/939606582134/scratchpad/l2591/load.py').read())
import numpy as np
from fractions import Fraction
from tools.omr.staged import bar_truth as B
MODE=os.environ.get('MODE','step'); plate=sys.argv[1]; pages=[int(x) for x in sys.argv[2].split(',')]; arm=sys.argv[3] if len(sys.argv)>3 else 'off'
rec=load(plate,arm); obs=rec['observations']; vs=rec['verdicts']
gb={o['subject']:o for o in obs if o['quantity']=='glyph_box'}
pos={o['subject']:o['detail'].get('rounded') for o in obs if o['quantity']=='notehead_staff_position'}
posraw={o['subject']:o.get('value') for o in obs if o['quantity']=='notehead_staff_position'}
ncls={o['subject']:o.get('value') for o in obs if o['quantity']=='notehead_class'}
parows={o['id']:o for o in obs if o['quantity']=='page_arc'}
staffl={o['subject']:o['value'] for o in obs if o['quantity']=='staff_lines'}
runs=[]
for v in vs:
    if v['quantity']=='page_arc_binding':
        p=int(v['subject'].split('/')[1])
        if p in pages: runs_p={x['row']:x for x in v['detail']['runs']}; 
        else: continue
        for x in v['detail']['runs']: x['_page']=p
        globals().setdefault('RB',{})[p]=v['detail']['runs']
syms=json.load(open('%s/base/%s.%s.symbols.json'%(S,plate,arm))) if arm=='off' else json.load(open('%s/arm/%s.%s.symbols.json'%(S,plate,arm)))
hosts=syms['hosts']; hb=collections.defaultdict(list)
for h in hosts:
    if h['kind']=='note': hb[h['rg']].append(h)
truth=B.load_truth(plate)
tb={}
for (pl,pg),bars in truth.items():
    for b in bars:
        pl_=b['place']; tb[(pg,pl_['system'],pl_['staff'],pl_['cell'])]=b
rgb={p:np.load('%s/../rgb_%s_%d.npy'%(S,plate,p),mmap_mode='r') for p in pages}
def cellk(g): return tuple(int(x) for x in g.split('/')[1:5])
def box(g): return gb[g]['detail']['bbox_page_px']
def cx(g): b=box(g); return (b[0]+b[2])/2
def cy(g): b=box(g); return (b[1]+b[3])/2
def heads_in(c):
    pre='glyph/%d/%d/%d/%d/'%c
    return [k for k,o in gb.items() if k.startswith(pre) and o['detail'].get('category')=='notehead']
def columns(c,sp):
    hs=sorted(heads_in(c),key=cx); cols=[]
    for h in hs:
        if cols and cx(h)-cx(cols[-1][-1])<0.9*sp: cols[-1].append(h)
        else: cols.append([h])
    return cols
def onset_of(g,sp):
    hs=hb.get(g)
    if hs: return float(Fraction(hs[0]['onset'])), 'written'
    c=cellk(g); tbar=tb.get(c)
    if not tbar: return None,'no truth bar'
    cols=columns(c,sp); idx=[i for i,col in enumerate(cols) if g in col]
    ons=sorted(set(t for v in B.parse_bar(tbar['events']) for t,e in zip(B.onsets(v),v)))
    if idx and len(cols)==len(ons): return ons[idx[0]],'by_column'
    return None,'columns %d onsets %d'%(len(cols),len(ons))
def truth_at(c,t):
    tbar=tb.get(c)
    if tbar is None: return None
    tied=[];  pitches=[]
    for v in B.parse_bar(tbar['events']):
        for tt,e in zip(B.onsets(v),v):
            if abs(tt-t)<1e-6 and not e['rest']:
                for p in e['pitches']:
                    nm=B.pname(p['step'],p['octave'],p['alter']); pitches.append(nm)
                    if B.ptied(p,e): tied.append(nm)
    ss=[tt for tok,tt in B.parse_marks(tbar.get('marks') or '') for nm in B.canon([tok]) if nm=='slur-start' and tt is not None and abs(tt-t)<1e-6]
    se=[tt for tok,tt in B.parse_marks(tbar.get('marks') or '') for nm in B.canon([tok]) if nm=='slur-stop' and tt is not None]
    return dict(tied=tied,pitches=pitches,slur_start=bool(ss),marks_done='marks' in (tbar.get('kinds_complete') or []), ties_done='ties' in (tbar.get('kinds_complete') or []))
def gray(p): 
    a=rgb[p]; return a
def local_lines(p,x,yc,sp):
    """staff line rows near yc in a column window at x (dark rows), from the print."""
    a=rgb[p]; x0=int(max(0,x-1.5*sp)); x1=int(x+1.5*sp); y0=int(yc-4*sp); y1=int(yc+4*sp)
    win=np.asarray(a[y0:y1,x0:x1]).mean(axis=2) if a.ndim==3 else np.asarray(a[y0:y1,x0:x1])
    dark=(win<128).mean(axis=1)
    rows=[y0+i for i,d in enumerate(dark) if d>0.6]
    lines=[]
    for r in rows:
        if lines and r-lines[-1][-1]<=1: lines[-1].append(r)
        else: lines.append([r])
    return [sum(l)/len(l) for l in lines]
def end_pos(p,staff_key,x,y,sp):
    """the arc end's height in steps below the staff's top line, measured against the staff lines at the end's own x"""
    L=staffl.get(staff_key)
    if not L: return None
    # predicted line rows near x: shift the record's lines by local evidence
    ll=local_lines(p,x,(L[0]+L[-1])/2,sp)
    best=None
    for off in np.arange(-0.6*sp,0.6*sp,0.5):
        sc=sum(min([abs(l-(L0+off)) for l in ll] or [99])<1.5 for L0 in L)
        if best is None or sc>best[0]: best=(sc,off)
    top=L[0]+(best[1] if best and best[0]>=3 else 0)
    return (y-top)/(sp/2.0), (best[0] if best else 0)
out=[]
for p in pages:
    for r in RB.get(p,[]):
        ke=r.get('kind_evidence') or {}
        a,z=r.get('start') or ke.get('start'),r.get('stop') or ke.get('stop')
        if not a or not z: continue
        if a not in pos or z not in pos or pos[a] is None or pos[z] is None: continue
        if cellk(a)[:3]!=cellk(z)[:3]: continue
        d=abs(pos[a]-pos[z])
        if MODE=='step' and d!=1: continue
        if MODE=='conf' and not (str(r.get('why') or '').startswith('step_conflict') or (ke.get('start_step') is not None and ke.get('stop_step') is not None and ke['start_step']!=ke['stop_step'] and d==0)): continue
        o=parows[r['row']]['detail']; sp=o['space_page_px']
        e0,e1=o['ends'][0],o['ends'][-1]
        pts=o['points']; ymid=pts[len(pts)//2][1]
        side='above' if ymid < (e0[1]+e1[1])/2 else 'below'
        sk='staff/%d/%d/%d'%cellk(a)[:3]
        ep0=end_pos(p,sk,e0[0],e0[1],sp); ep1=end_pos(p,sk,e1[0],e1[1],sp)
        ce=o.get('core_ends') or [e0[:2],e1[:2]]
        cp0=end_pos(p,sk,ce[0][0],ce[0][1],sp); cp1=end_pos(p,sk,ce[-1][0],ce[-1][1],sp)
        ta,sa_=onset_of(a,sp); tz,sz_=onset_of(z,sp)
        T=truth_at(cellk(a),ta) if ta is not None else None
        # label
        lab='?'
        if T:
            if T['tied'] and T['slur_start']: lab='both'
            elif T['tied']: lab='tie'
            elif T['slur_start']: lab='slur'
            else: lab='neither'
        # partner arc: another run from the same column of the start cell to the same stop cell, other side
        partner=[]
        for r2 in RB.get(p,[]):
            if r2 is r: continue
            a2,z2=r2.get('start'),r2.get('stop')
            if not a2 or not z2 or cellk(a2)!=cellk(a) or cellk(z2)!=cellk(z): continue
            if abs(cx(a2)-cx(a))>1.0*sp or a2==a: continue
            o2=parows[r2['row']]['detail']; m2=o2['points'][len(o2['points'])//2][1]; s2='above' if m2<(o2['ends'][0][1]+o2['ends'][-1][1])/2 else 'below'
            partner.append(dict(row=r2['row'],status=r2['status'],kind=r2.get('kind'),why=r2.get('why'),side=s2,same=(pos.get(a2)==pos.get(z2))))
        ca_cols=columns(cellk(a),sp); cz_cols=columns(cellk(z),sp)
        out.append(dict(plate=plate,page=p,row=r['row'],status=r['status'],kind=r.get('kind'),why=r.get('why'),start=a,stop=z,pa=pos[a],pz=pos[z],
            raw=[posraw.get(a),posraw.get(z)],cls=[ncls.get(a),ncls.get(z)],written=[[h['pitch'] for h in hb.get(a,[])],[h['pitch'] for h in hb.get(z,[])]],
            onsets=[ta,tz,sa_,sz_],truth=T,label=lab,side=side,cross=cellk(a)[3]!=cellk(z)[3],width_sp=o.get('width_spaces'),sag=o.get('sagitta_spaces'),
            end_steps=[ep0,ep1],core_steps=[cp0,cp1],dy_ends_sp=abs(e0[1]-e1[1])/sp,partner=partner,ncols=[len(ca_cols),len(cz_cols)],
            ncol_heads=[[len(c) for c in ca_cols],[len(c) for c in cz_cols]],where='%s'%(tb.get(cellk(a)) or {}).get('place',{}).get('staff_name','?')+' bar '+str((tb.get(cellk(a)) or {}).get('place',{}).get('bar','?'))))
json.dump(out,open(('%s/bnd_%s_%s.json' if MODE=='step' else '%s/conf_%s_%s.json')%(S,plate,arm),'w'),indent=1,default=str)
for x in out:
    es=x['end_steps']; cs=x['core_steps']
    f=lambda e: None if e is None else round(e[0],2)
    print(x['page'],x['where'],x['row'],x['status'][:4],x['kind'] or x['why'],'pos',x['pa'],x['pz'],'w',x['written'],'| truth',x['label'],(x['truth'] or {}).get('tied'),'| side',x['side'],'cross',x['cross'],
          '| ends',f(es[0]),f(es[1]),'core',f(cs[0]),f(cs[1]),'| cols',x['ncols'],x['ncol_heads'],'| partner',[(q['status'][:4],q['kind'] or q['why'],q['side'],q['same']) for q in x['partner']], x['onsets'][2:])
