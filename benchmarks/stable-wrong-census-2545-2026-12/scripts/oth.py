import pickle,sys,json
S='/private/tmp/claude-501/s/939606582134/scratchpad/w/'
byc,other=pickle.load(open(S+sys.argv[1]+'.pkl','rb'))
pat=sys.argv[2]; q=sys.argv[3] if len(sys.argv)>3 else None
for s in sorted(other):
    if not s.startswith(pat): continue
    for o in other[s]:
        if q and o['quantity']!=q: continue
        v=json.dumps(o.get('value'),default=str)
        print(s,o['_k'],o['quantity'],o.get('outcome'),v[:400],o.get('reason'),o.get('decider') or o.get('reader'))
