exec(open('/private/tmp/claude-501/s/939606582134/scratchpad/l2591/load.py').read())
from fractions import Fraction
plate=sys.argv[1]; pages=[int(x) for x in sys.argv[2].split(',')]
rec=load(plate,'off'); obs=rec['observations']; vs=rec['verdicts']
gb={o['subject']:o for o in obs if o['quantity']=='glyph_box'}
pos={o['subject']:o['detail'].get('rounded') for o in obs if o['quantity']=='notehead_staff_position'}
parows={o['id']:o for o in obs if o['quantity']=='page_arc'}
cells={o['subject']:o['value'] for o in obs if o['quantity']=='cell_box'}
RB={}
for v in vs:
    if v['quantity']=='page_arc_binding': RB[int(v['subject'].split('/')[1])]=v['detail']['runs']
syms=json.load(open('%s/base/%s.off.symbols.json'%(S,plate))); hosts=syms['hosts']
P=lambda x: (lambda m: m.group(1)+{'b':'-1','bb':'-2','#':'1','##':'2'}.get(m.group(2) or '','')+m.group(3))(re.match(r'([A-G])(bb|b|##|#)?(-?\d+)$',x))
items=[]
for pg in pages: items+=json.load(open('%s/base/score_%s_%d.json'%(S,plate,pg)))['items']
bar_of=lambda it: int(it['where'].split('bar ')[1].split()[0]); inst=lambda it: it['where'].split(' bar')[0]
part_of={}
for h in hosts:
    if h['kind']=='note' and h['rg']: part_of.setdefault(tuple(int(x) for x in h['rg'].split('/')[1:4]),collections.Counter())[h['part']]+=1
part_of={k:v.most_common(1)[0][0] for k,v in part_of.items()}
pit={}
for it in items:
    if it['kind']=='pitch': pit.setdefault((inst(it),bar_of(it),it['t'],it['truth']),it)
place={}  # (inst,bar)->(page,system,staff,cell)
for it in items: place[(inst(it),bar_of(it))]=(it['page'],it['system'],it['staff'],it['cell'])
def host(I,bar,t,pitch):
    c=place.get((I,bar)); 
    if not c: return None
    pt=part_of.get(c[:3])
    for h in hosts:
        if h['kind']=='note' and h['part']==pt and h['measure']==str(bar) and h['pitch']==P(pitch) and abs(float(Fraction(h['onset']))-t)<1e-6: return h
def cx(g): b=gb[g]['detail']['bbox_page_px']; return (b[0]+b[2])/2
def heads_near(c,x,sp):
    pre='glyph/%d/%d/%d/%d/'%c
    return [(k,pos.get(k)) for k,o in gb.items() if k.startswith(pre) and o['detail'].get('category')=='notehead' and abs(cx(k)-x)<2.5*sp]
out=[]
for it in items:
    if it['kind']!='tie' or it['truth']!='tied' or it['verdict']=='right': continue
    b=bar_of(it); I=inst(it); pitch=it['sub'].split()[-1]; t=it['t']
    own=pit.get((I,b,t,pitch)); far=pit.get((I,b+1,0.0,pitch))
    ownR=own and own['verdict']=='right'; farR=far and far['verdict']=='right'
    if ownR and farR: grp='both notes right (arc own)'; R=None
    elif ownR: grp='far lost'; R=host(I,b,t,pitch); lost=(b+1,0.0); lv=far
    elif farR: grp='own lost'; R=host(I,b+1,0.0,pitch); lost=(b,t); lv=own
    else: grp='both lost'; R=None
    rec_=dict(plate=plate,where=it['where'],sub=it['sub'],verdict=it['verdict'],grp=grp)
    if R is None or R.get('rg') is None:
        rec_['case']='no right note' if grp!='both notes right (arc own)' else 'arc own'; out.append(rec_); continue
    rec_['lost_got']=(lv or {}).get('got'); rec_['lost_verdict']=(lv or {}).get('verdict')
    Rg=R['rg']; Rp=pos.get(Rg); pg=int(Rg.split('/')[1])
    lc=place.get((I,lost[0]))
    arcs=[]
    for r in RB.get(pg,[])+(RB.get(lc[0],[]) if lc and lc[0]!=pg else []):
        sides=[(s,(r.get(s) or {}).get('head')) for s in ('left','right')]
        mine=[s for s,h in sides if h==Rg] or ([ 'left'] if r.get('start')==Rg else ['right'] if r.get('stop')==Rg else [])
        if not mine: continue
        other='right' if mine[0]=='left' else 'left'
        # direction: the lost note must be on the other side in time
        if (grp=='own lost' and other!='left') or (grp=='far lost' and other!='right'): continue
        od=r.get(other) or {}
        o=parows[r['row']]['detail']; sp=o['space_page_px']; ex,ey=(o['ends'][0] if other=='left' else o['ends'][-1])[:2]
        oh=od.get('head')
        a=dict(row=r['row'],status=r['status'],kind=r.get('kind'),why=r.get('why'),other_head=oh,other_pos=pos.get(oh) if oh else None,Rpos=Rp,
               unbound=od.get('unbound'),edge=od.get('edge'))
        if lc and lc[0]==pg:
            a['boxes_near_end']=[(k.split('/')[-1],p_) for k,p_ in heads_near(lc,ex,sp)]
        arcs.append(a)
    if not arcs: case='no arc from the right note'
    else:
        cs=[]
        for a in arcs:
            if a['other_head']:
                d=None if a['other_pos'] is None or Rp is None else a['other_pos']-Rp
                cs.append('bound, other head %s'%('same step' if d==0 else 'one step off' if d in (1,-1) else 'off by %s'%d))
            elif a['edge']: cs.append('end at system edge')
            else:
                bx=a.get('boxes_near_end') or []
                if any(p_==Rp for _,p_ in bx): cs.append('unbound, a box AT the tie step')
                elif any(p_ is not None and Rp is not None and abs(p_-Rp)==1 for _,p_ in bx): cs.append('unbound, a box one step off only')
                elif bx: cs.append('unbound, boxes elsewhere')
                else: cs.append('unbound, no box')
        case=' | '.join(sorted(set(cs)))
    rec_['case']=case; rec_['arcs']=arcs; out.append(rec_)
json.dump(out,open('%s/micro_%s.json'%(S,plate),'w'),indent=1,default=str)
for x in out: print('%-9s %-22s %-10s %-6s %-12s got %-8s | %s'%(x['plate'][:3],x['where'],x['sub'][-6:],x['verdict'][:5],x['grp'],x.get('lost_got'),x['case']))
print(collections.Counter(x['case'] for x in out))
