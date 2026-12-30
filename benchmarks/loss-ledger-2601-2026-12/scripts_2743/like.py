import json,collections,re
R=json.load(open('/private/tmp/claude-501/s/856574397030/scratchpad/l2743/rows_aside.json'))
L=[r for r in R if not r['claim']]; F=[r for r in L if r['first_loss']]
def like(r):
    c=r['cause'].split()[0]; rs=str(r['reason']); st=r['stage']; how=str(r['how'])
    if c in('C10','C11'):
        if r['sub'].startswith('seen arc') and r['his']=='none': return 'A4 curve drawn (blue) that he does not have'
        if r['sub'].startswith('extra'): return 'A5 curve written where he has none'
        if rs in('end_unbound','system_edge','step_conflict') or 'not bound' in rs or "not named" in rs: return 'A1 curve seen, not bound to its two notes'
        if 'no arc run' in rs: return 'A3 curve never traced'
        return 'A2 curve bound to notes, written as the other kind or on other notes'
    if c=='C01':
        if st.startswith('EXPORT: written at another'): return 'T bar time slid (EXPORT)'
        return 'N1 head boxed, its step read wrong (restate_pitch)'
    if c in('C06','C05'):
        if rs=='owned_by_another_staff': return 'N2 head given to the neighbouring staff'
        if st.startswith('GATHER: never'): return 'N4 head never boxed'
        if 'another written' in st or st.startswith('GATHER: boxed as another'): return "N3 the head's ink sits under another mark's box (or one box, two heads)"
        return 'N5 head boxed, refused or left open at ADJUDICATE'
    if c=='C04':
        if 'dot' in rs or (r['his'] and r['ours'] and r['his'].replace('.','').isdigit() and r['ours'].replace('.','').isdigit() and abs(float(r['his'])-1.5*float(r['ours']))<1e-6): return 'V1 an augmentation dot not used'
        return 'V2 length: fill, flag or beam read wrong / chosen by the bar'
    if c=='C08a': 
        return {'EXPORT':'R2 rest read, held or moved when the file is written'}.get(st.split(':')[0],'R1 rest not found or left open')
    if c in('C02a',): return 'S1 sign before the note never read'
    if c=='C02b': return 'S2 sign found, its shape read wrong'
    if c=='C02c': return 'S3 sign read, bound elsewhere or left open'
    return 'x '+r['cause']
g=collections.defaultdict(list)
for r in F: g[like(r)].append(r)
def n(rr,p): x=[r for r in rr if (r['plate']=='brahms')==(p=='B')]; return len(x), sum(r.get('hanging') or 0 for r in x)
# hanging rows that survive (their own root left)
for k,rr in sorted(g.items(),key=lambda kv:-(len(kv[1])+sum(r.get('hanging') or 0 for r in kv[1]))):
    b=n(rr,'B'); l=n(rr,'L')
    pages=collections.Counter(('B' if r['plate']=='brahms' else 'L')+str(r['page']) for r in rr)
    print('%-80s B %d+%d  L %d+%d  total %d  %s'%(k,b[0],b[1],l[0],l[1],sum(b)+sum(l),dict(pages)))
