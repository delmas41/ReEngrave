import json,collections,sys
S='/private/tmp/claude-501/s/856574397030/scratchpad/l2743'
exec(open(S+'/load.py').read())
rows=load()
G=json.load(open(S+'/gain.json'))
claim=collections.defaultdict(set)
for lane,pl,pg,g,bad,off in G:
    if g is None or lane.startswith('CONTROL') or 'read today' in lane: continue
    name=lane.split(' words')[0]+(' words' if 'words' in lane else '')
    for k in g:
        plate,kind,page,sy,st,c,sub=k
        claim[(plate,kind,page,sy,st,c,sub)].add(name)
def key(r):
    bt,pg,sy,st,c,sub=r['key']
    return (r['plate'],bt,pg,sy,st,c,str(sub))
matched=set()
for r in rows:
    k=key(r); r['claim']=sorted(claim.get(k,[]))
    if not r['claim'] and r['bt_kind'] in('pitch','value'):
        for o in('pitch','value'):
            k2=(k[0],o)+k[2:]
            if k2 in claim: r['claim']=sorted(claim[k2]); matched.add(k2)
    if r['claim']: matched.add(k)
# a row hanging on a claimed first loss goes with it
roots={(r['read'],tuple(r['key'])):r['claim'] for r in rows if r['first_loss'] and r['claim']}
for r in rows:
    if not r['first_loss'] and not r['claim'] and r['root'] and (r['read'],tuple(r['root'])) in roots:
        r['claim_root']=roots[(r['read'],tuple(r['root']))]
# items: claimed by the lane's own arm
lit=lambda r:r['plate']!='brahms'
items=rows
un=[k for k in claim if k not in matched and not (k[1] in('pitch','value') and any((k[0],o)+k[2:] in matched for o in('pitch','value')))]
print('rows',len(rows),'claim keys',len(claim),'claim keys with no ledger row',len(un))
for k in un[:30]: print('   no row:',k,sorted(claim[k]))
F=[r for r in rows if r['first_loss']]
print('first losses',len(F),'hanging',len(rows)-len(F))
def size(rr): return len(rr)+sum(x.get('hanging') or 0 for x in rr)
by=collections.defaultdict(lambda:collections.Counter())
for r in rows:
    for l in r['claim']: by[l][(r['plate'],r['page'])]+=1
print('\nROWS (first or hanging) each lane takes, by page')
for l,c in sorted(by.items()): print(l,sum(c.values()),dict(c))
both=[r for r in rows if len(r['claim'])>1]
print('rows claimed by two or more lanes',len(both),collections.Counter(tuple(r['claim']) for r in both))
# per cause: how many rows each lane takes, grouped under the root's cause
rootcause={(r['read'],tuple(r['key'])):r['cause'] for r in F}
def cause_of(r): return r.get('cause') or rootcause.get((r['read'],tuple(r['root'])),'(root not a row)')
C=collections.defaultdict(lambda:collections.Counter())
for r in rows:
    pl='L' if lit(r) else 'B'
    c=cause_of(r); C[c][pl+'all']+=1
    if r['claim']: C[c][pl+'aside']+=1; [C[c].update([l]) for l in r['claim']]
    else: C[c][pl+'left']+=1
print('\n| cause | Brahms rows | taken | left | Litolff rows | taken | left | taken by')
for c,v in sorted(C.items(),key=lambda kv:-(kv[1]['Bleft']+kv[1]['Lleft'])):
    print('|',c,'|',v['Ball'],v['Baside'],v['Bleft'],'|',v['Lall'],v['Laside'],v['Lleft'],'|',{k:n for k,n in v.items() if k[0]=='2'})
T=collections.Counter(); [T.update([('L' if lit(r) else 'B')+('aside' if r['claim'] else 'left')]) for r in rows]; print(T)
json.dump([dict(r,cause_root=cause_of(r)) for r in rows],open(S+'/rows_aside.json','w'),default=str)
