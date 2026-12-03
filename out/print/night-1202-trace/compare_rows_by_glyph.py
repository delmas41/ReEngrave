import json,sys
S='/private/tmp/claude-501/-Users-seanjohnson-Desktop-ReEngrave--claude-worktrees-session-manager-onboarding-c53b7e/e142ceb2-5a36-4ebc-8cc0-8eb1f032def3/scratchpad/t/'
pre,a,b=sys.argv[1:4]; gl=sys.argv[4:]
def load(r):
    h=json.load(open(S+f'{pre}_{r}.json'))
    d={}
    for x in h:
        o=x['o']; s=o.get('subject')
        if s in gl:
            d.setdefault((s,o.get('quantity')),[]).append(o)
    return d
A,B=load(a),load(b)
for k in sorted(set(A)|set(B), key=str):
    va=[json.dumps(o.get('value'),default=str) for o in A.get(k,[])]
    vb=[json.dumps(o.get('value'),default=str) for o in B.get(k,[])]
    tag='SAME' if va==vb else 'DIFF'
    print(tag,k, '|', va[:2],'->',vb[:2], '| reader', [o.get('reader') for o in B.get(k,[])][:1])
    if tag=='DIFF' or k[1] in('duration','chord_value','ink_owner'):
        for r,L in ((a,A),(b,B)):
            for o in L.get(k,[]): print('     ',r,json.dumps(o.get('detail'),default=str)[:900])
