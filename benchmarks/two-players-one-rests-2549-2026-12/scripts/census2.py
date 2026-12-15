"""Step 0 census (no code change): bars on two-player wind/brass staves where the voices abstain or are one voice while
the bar holds marks of two players; every rest refused on such a staff. python3 census.py PKL MOVEMENT [--dump out.json]"""
import pickle, sys, json, collections
sys.path.insert(0,'/Users/seanjohnson/Desktop/ReEngrave/.claude/worktrees/agent-affb7164634c04013')
from tools.omr.staged.export import staff_unison_family, FAMILY_WIND
pk, mvt = sys.argv[1], sys.argv[2]
K = pickle.load(open(pk,'rb'))['kept']
# single-player wind staves (ours: the instrument plays alone on its staff in these works)
ONE = {'Piccolo','Contrabassoon','Tuba','Bass Trombone','English Horn','Cor Anglais','Bass Clarinet'}
if mvt=='mozart': ONE.add('Flute')     # Mozart 40: one flute
def final(rows):
    sup={r.get('supersedes') for r in rows if r.get('supersedes')}
    out={}
    for r in rows:
        if r['id'] in sup: continue
        out[r['subject']]=r
    return out
V={q:final([r for r in K.get(q,[]) if r['_k']=='v']) for q in ('voices','rest_is_not_a_rest','notehead_is_not_a_notehead','duration','stem_direction','event','part_name','meter')}
box={}
for r in K['glyph_box']:
    if r['_k']=='o': box[r['subject']]=r
lines={r['subject']:[float(x) for x in r['value']] for r in K['staff_lines']}
spacing={r['subject']:float(r['value']) for r in K['staff_spacing']}
def staff_of(s): p=s.split('/'); return 'staff/%s/%s/%s'%tuple(p[1:4])
def cell_of(s): p=s.split('/'); return 'cell/%s/%s/%s/%s'%tuple(p[1:5])
def gsub(cell,g): return 'glyph/'+'/'.join(cell.split('/')[1:])+'/%d'%g
names={s:r['value'] for s,r in V['part_name'].items() if r['outcome']=='decided'}
two_player={s for s,n in names.items() if staff_unison_family(n)==FAMILY_WIND and n not in ONE}
def refused(q,g):
    r=V[q].get(g); return r is not None and r['outcome']=='decided' and r['value'] is True
def beats(g):
    r=V['duration'].get(g)
    if r and r['outcome']=='decided' and isinstance(r['value'],dict) and r['value'].get('beats') is not None: return float(r['value']['beats'])
    return None
def ybox(g):
    b=box.get(g); 
    if not b: return None
    bp=b['detail'].get('bbox_page_px'); return [float(x) for x in bp] if bp else None
def step(g):
    """rest centre in staff steps, bottom line 0, top line 8, against this staff's lines (OURS: staff-wide lines, not local)"""
    bb=ybox(g); L=lines.get(staff_of(g))
    if not bb or not L: return None
    yc=(bb[1]+bb[3])/2; half=(L[-1]-L[0])/8.0
    return (L[-1]-yc)/half
def side(g):
    s=step(g)
    if s is None: return None
    return 'upper' if s>=5.5 else 'lower' if s<=2.5 else None
def meter_q(cell):
    p=cell.split('/'); m=V['meter'].get('system/%s/%s'%(p[1],p[2]))
    if not m or m['outcome']!='decided': return None
    val=m['value']; segs=val.get('segments') if isinstance(val,dict) else None
    seg=val
    if segs:
        c=int(p[4]); seg=None
        for sg in segs:
            if sg.get('from_cell',0)<=c: seg=sg
        seg=seg or segs[0]
    try: return float(seg['numerator'])*4/float(seg['denominator'])
    except Exception: return None
bars=[]; rests=[]
for cell,vv in V['voices'].items():
    st=staff_of(cell)
    if st not in two_player: continue
    ev=V['event'].get(cell)
    events=(ev['value'] or {}).get('events') if ev and ev['outcome']=='decided' else None
    glyphs=[s for s in V['rest_is_not_a_rest'] if cell_of(s)==cell] if False else None
    rec={'mvt':mvt,'cell':cell,'name':names[st],'voices':vv['outcome'],'vreason':vv['reason'],'vdetail':vv.get('detail') or {},
         'n_voices':(vv['value'] or {}).get('n_voices') if vv['outcome']=='decided' else None}
    bars.append((rec,events))
# rests on two-player staves
for g,r in V['rest_is_not_a_rest'].items():
    if staff_of(g) in two_player:
        rests.append({'g':g,'reason':r['reason'],'refused':r['outcome']=='decided' and r['value'] is True,'decider':r['decider'],
                      'cls':(box.get(g) or {}).get('value',[None])[0],'step':step(g),'detail':{k:(r.get('detail') or {}).get(k) for k in ('beyond_the_band_spaces','vertical_limit_spaces','stroke_into_head','edge_distance_page_px')}})
rest_by_cell=collections.defaultdict(list)
for x in rests: rest_by_cell[cell_of(x['g'])].append(x)
out=[]
for rec,events in bars:
    cell=rec['cell']
    if not events: 
        rec['two']=False; out.append(rec); continue
    live=[]; dirs=set(); rest_x=[]; note_x=[]; chord2=False
    for e in events:
        gs=[gsub(cell,g) for g in e.get('glyphs') or []]
        if e.get('kind')=='rest':
            for g in gs:
                bb=ybox(g)
                if bb: rest_x.append((bb[0],bb[2],g))
            continue
        lv=[g for g in gs if not refused('notehead_is_not_a_notehead',g)]
        if len(lv)>=2: chord2=True
        for g in lv:
            d=V['stem_direction'].get(g)
            if d and d['outcome']=='decided': dirs.add(d['value'])
            bb=ybox(g)
            if bb: note_x.append((bb[0],bb[2]))
    sp=spacing.get(staff_of(cell)) or 20
    rest_over_note=any(min(rx1,nx1)-max(rx0,nx0)> -0.3*sp for rx0,rx1,_ in rest_x for nx0,nx1 in note_x)
    disp=any(side(g) for _,_,g in rest_x) and bool(note_x)
    rec['ev']={'updown':dirs>={'up','down'},'chord2':chord2,'rest_over_note':rest_over_note,'displaced_rest':disp}
    rec['two']= rec['ev']['updown'] or rest_over_note or disp
    # first cause
    one = rec['voices']!='decided' or rec['n_voices']==1
    rec['in_scope']= rec['two'] and one
    rr=[x for x in rest_by_cell.get(cell,[]) if x['refused']]
    cause=None
    if rec['in_scope']:
        nb=[x for x in rr if x['reason'] in ('rest_clipped_by_crop',)]
        own=[x for x in rr if x['reason'] in ('rest_outside_its_staff','rest_stroke_into_a_head','rest_has_a_stem')]
        PRI=['rest_outside_its_staff','rest_stroke_into_a_head','rest_has_a_stem']
        own.sort(key=lambda x: PRI.index(x['reason']) if x['reason'] in PRI else 9)
        if own: cause='A rest refused: '+own[0]['reason']
        elif rec['vreason']=='no_voice_convention_fits':
            d=rec['vdetail']; tgt=d.get('target_quarters'); sq=d.get('stream_quarters'); tgt=float(tgt) if tgt is not None else None; sq=[float(x) if x is not None else None for x in sq] if sq else sq
            if d.get('why')=='no_meter': cause='B abstain: no meter'
            elif sq is None: cause='B abstain: one stream sum unknown / not two streams'
            elif None in sq: cause='B abstain: a duration not decided'
            else:
                # counterfactual: each live rest in ONE stream only, by its height
                rsum={'upper':0.0,'lower':0.0,None:0.0}; unknown=False
                for _,_,g in rest_x:
                    if refused('rest_is_not_a_rest',g): continue
                    b=beats(g)
                    if b is None: unknown=True; continue
                    rsum[side(g)]+=b
                both=rsum['upper']+rsum['lower']+rsum[None]
                up_wo=sq[0]-both; dn_wo=sq[1]-both
                a=up_wo+rsum['upper']+rsum[None]; b_=dn_wo+rsum['lower']+rsum[None]
                rec['cf']={'target':tgt,'streams':sq,'rests_up':rsum['upper'],'rests_low':rsum['lower'],'rests_mid':rsum[None],'cf':[a,b_]}
                if both>0 and abs(a-tgt)<1e-6 and abs(b_-tgt)<1e-6: cause='B abstain: rests counted in both voices (each in its own, both fill)'
                elif both>0 and (abs(a-tgt)<1e-6 or abs(b_-tgt)<1e-6): cause='B abstain: rests in both voices AND one voice short'
                else: cause='B abstain: voice sums do not close'
        elif rec['vreason']=='nothing_to_split': cause='D event not grouped (nothing_to_split)'
        elif rec['voices']=='decided' and rec['n_voices']==1:
            tgt=meter_q(cell)
            nsum=0.0; rsum=0.0; ok=True
            for e in events:
                gs=[gsub(cell,g) for g in e.get('glyphs') or []]
                if e.get('kind')=='rest':
                    for g in gs:
                        if refused('rest_is_not_a_rest',g): continue
                        b=beats(g); 
                        if b is None: ok=False
                        else: rsum+=b
                else:
                    lv=[g for g in gs if not refused('notehead_is_not_a_notehead',g)]
                    if not lv: continue
                    b=beats(lv[0])
                    if b is None: ok=False
                    else: nsum+=b
            rec['sums']={'target':tgt,'notes':nsum,'rests':rsum,'ok':ok}
            if tgt is None or not ok: cause='D one voice, sums unknown (%s)'%rec['vreason']
            elif abs(nsum+rsum-tgt)<1e-6: cause='X one voice and it adds up (not a failure)'
            elif abs(nsum-tgt)<1e-6 and rsum>0: cause='E one voice: notes fill the bar, the other player has only rests (%s)'%('they fill too' if abs(rsum-tgt)<1e-6 else 'rests do not fill')
            else: cause='D one voice, sums open (%s)'%rec['vreason']
        else: cause='D other: %s %s'%(rec['voices'],rec['vreason'])
    rec['cause']=cause
    rec['clipped_piece']=bool(rec['in_scope'] and [x for x in rr if x['reason']=='rest_clipped_by_crop'])
    if cause and cause.startswith('X'): rec['in_scope']=False
    out.append(rec)
c=collections.Counter(r['cause'] for r in out if r.get('in_scope'))
print('== %s: two-player wind/brass staves %d, bars %d, in scope %d'%(mvt,len(two_player),len(out),sum(1 for r in out if r.get('in_scope'))))
for k,n in c.most_common(): print('  %4d  %s'%(n,k))
rc=collections.Counter((x['reason']) for x in rests if x['refused'])
print('  refused rests on such staves: %d of %d; by reason: %s'%(sum(1 for x in rests if x['refused']),len(rests),rc.most_common()))
if '--dump' in sys.argv:
    json.dump({'bars':out,'rests':rests},open(sys.argv[sys.argv.index('--dump')+1],'w'),default=str)
