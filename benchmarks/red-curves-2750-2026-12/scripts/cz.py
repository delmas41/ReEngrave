import pickle,collections,re
rows=pickle.load(open('rows.pkl','rb'))
nw=[r for r in rows if r['end'].startswith('not written')]
NEAR=2.0
def cause(r):
    w=r['why']
    if 'claimed_by' in w: return 'F not an arc (ink claimed)'
    if 'second_trace' in w: return 'E second copy (same ink)'
    if 'no_note_of' in w or 'not in the file' in w or 'slur_bound_end_not' in w: return 'A end note not in file'
    if r['bind']=='system_edge': return 'B system edge half'
    if 'already_has_a_curve' in w: return 'E2 curve already on these two notes'
    if 'two_voices' in w: return 'D two voices'
    if r['bind']=='end_unbound': return 'C end not named by binder'
    return 'other'
def geo(r):
    if 'tips' not in r: return 'no geometry'
    a,b=r['tips']
    na=a[0][1] if a and a[0][0]<=NEAR else None; nb=b[0][1] if b and b[0][0]<=NEAR else None
    if na and nb: return 'both, one note' if na==nb else 'both, two notes'
    return 'one tip only' if (na or nb) else 'neither'
for r in nw: r['cause']=cause(r); r['geo']=geo(r)
