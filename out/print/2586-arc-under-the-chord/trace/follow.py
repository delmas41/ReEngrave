import re
exec(open('/private/tmp/claude-501/s/939606582134/scratchpad/l2586/trace3.py').read().split("rows=[]")[0])
from fractions import Fraction
OF=lambda x: float(Fraction(x))
host_by_rg=collections.defaultdict(list)
for h in hosts:
    if h['kind']=='note': host_by_rg[h['rg']].append(h)
items=[]
for tf in tfiles:
    d=json.load(open('/private/tmp/claude-501/s/939606582134/scratchpad/l2586/base/%s.json'%tf)); items+=d['items']
def bar_of(it): return int(it['where'].split('bar ')[1].split()[0])
def inst(it): return it['where'].split(' bar')[0]
right_pitch={}   # (inst,bar,t,pitch)->True
for it in items:
    if it['kind']=='pitch' and it['verdict']=='right': right_pitch[(inst(it),bar_of(it),it['t'],it['truth'])]=it
# part per instrument name
part_inst={}
for it in items:
    if it['kind']=='pitch' and it['verdict']=='right':
        pt=part_of.get((it['page'],it['system'],it['staff']))
        if pt: part_inst[inst(it)]=pt
def cell_of(instr,bar):
    pt=part_inst.get(instr); cs=set()
    for h in hosts:
        if h['part']==pt and h['measure']==str(bar): cs.add(tuple(int(x) for x in h['rg'].split('/')[1:5]))
    return sorted(cs)[0] if cs else None
def right_host(instr,bar,t,pitch):
    if (instr,bar,t,pitch) not in right_pitch: return None
    pt=part_inst.get(instr)
    for h in hosts:
        if h['kind']=='note' and h['part']==pt and h['measure']==str(bar) and h['pitch']==P(pitch) and abs(OF(h['onset'])-t)<1e-6: return h
def cbox(c): return cells.get('cell/%d/%d/%d/%d'%c)
def arcs_between(ca,cb_,y,sp):
    """record arcs (page runs any state, old pairs) with one end in cell ca and the other in cell cb_, an end near height y"""
    out=[]
    A=cbox(ca); B=cbox(cb_)
    if not A or not B: return out
    for r in runs_by_page.get(ca[0],[])+(runs_by_page.get(cb_[0],[]) if cb_[0]!=ca[0] else []):
        o=parows.get(r['row'])
        if not o: continue
        e=o['detail']['ends']; (x0,y0),(x1,y1)=e[0][:2],e[-1][:2]
        if r.get('home') and r['home']!='staff/%d/%d/%d'%ca[:3] and r['home']!='staff/%d/%d/%d'%cb_[:3]: continue
        inA=lambda x,C: C[0]-1.5*sp<=x<=C[2]+1.5*sp
        if ca[:3]==cb_[:3]:
            if inA(x0,A) and inA(x1,B) and (abs(y0-y)<3*sp or abs(y1-y)<3*sp): out.append(('run',r['row'],r['status'],r.get('why'),r.get('kind')))
        else:   # across a break: piece leaving A or piece arriving at B
            if (inA(x0,A) and abs(y0-y)<3*sp and (r.get('right') or {}).get('edge')) or (inA(x1,B) and abs(y1-y)<3*sp and (r.get('left') or {}).get('edge')):
                out.append(('piece',r['row'],r['status'],r.get('why'),r.get('kind')))
    for g,v in tp.items():
        val=v.get('value')
        if isinstance(val,dict) and val.get('start') and val.get('stop'):
            cs=tuple(int(x) for x in val['start'].split('/')[1:5]); ce=tuple(int(x) for x in val['stop'].split('/')[1:5])
            if cs==ca and ce==cb_: out.append(('old',g,v['outcome'],v.get('reason'),None))
    return out
# --- Q1/Q2
groups={'start_lost':[], 'far_lost':[]}
for it in items:
    if it['kind']!='tie' or it['truth']!='tied': continue
    b=bar_of(it); pitch=it['sub'].split()[-1]; t=it['t']; I=inst(it)
    if it['verdict']=='unread':
        g='start_lost'; R=right_host(I,b+1,0.0,pitch); lost=(b,t); rb=(b+1,0.0)
    elif it['verdict']=='wrong' and not right_host(I,b+1,0.0,pitch):
        g='far_lost'; R=right_host(I,b,t,pitch); lost=(b+1,0.0); rb=(b,t)
    else: continue
    ca=cell_of(I,min(b,b+1)); cb_=cell_of(I,b+1)
    links=[]
    if R and ca and cb_:
        sp=cells and 15.75
        y=(R['box'][1]+R['box'][3])/2
        o_any=[o for o in parows.values() if o['subject']=='page/%d'%ca[0]]
        sp=o_any[0]['detail']['space_page_px'] if o_any else 15.75
        links=arcs_between(ca,cb_,y,sp)
    # what is at the lost place in the file
    got=[x for x in items if x['kind']=='pitch' and inst(x)==I and bar_of(x)==lost[0] and abs(x['t']-lost[1])<1e-6 and x['truth']==pitch]
    gv=got[0]['verdict'] if got else '?'; gg=got[0]['got'] if got else ''
    # other heads in the lost place that ARE right (chord partner)
    partner=[x['truth'] for x in items if x['kind']=='pitch' and inst(x)==I and bar_of(x)==lost[0] and abs(x['t']-lost[1])<1e-6 and x['verdict']=='right']
    groups[g].append(dict(plate=plate,page=it['page'],inst=I,bar=b,pitch=pitch,R=bool(R),links=links,lost_verdict=gv,lost_got=gg,partner=partner))
for g,rows in groups.items():
    for r in rows:
        print(g, r['plate'], 'p%d'%r['page'], r['inst'], r['bar'], r['pitch'], '| right partner', r['R'], '| lost note:', r['lost_verdict'], r['lost_got'] or '-', '| chord partners right', r['partner'], '| arcs', [(a[0],a[2],a[3]) for a in r['links']])
json.dump(groups,open('/private/tmp/claude-501/s/939606582134/scratchpad/l2586/follow_%s.json'%plate,'w'),indent=1)
# --- Q3
cnt=collections.Counter(); bad=[]
for p,rs in runs_by_page.items():
    if p not in pages: continue
    for r in rs:
        if r['status']!='written' or r.get('kind')!='tie': continue
        a=host_by_rg.get(r['start']) ; z=host_by_rg.get(r['stop'])
        if not a or not z: cnt['one end not written']+=1; bad.append((r['row'],'unwritten',r['start'],r['stop'])); continue
        pa=set(h['pitch'] for h in a); pz=set(h['pitch'] for h in z)
        if pa & pz: cnt['same written pitch']+=1
        else: cnt['different written pitch']+=1; bad.append((r['row'],'diff',sorted(pa),sorted(pz)))
print('Q3', plate, dict(cnt))
for b in bad: print('   ',b)
