"""EK: every stack (round ink two or more heads tall) as a CHORD: the places the ink gives its heads, against his chord there and against what is written on that ink today."""
import pickle,glob,collections,sys; S='/private/tmp/claude-501/s/856574397030/scratchpad/'
A=[r for f in sorted(glob.glob(S+'probeEK/v4.*.pkl')) for r in pickle.load(open(f,'rb'))]
cols,_,_=pickle.load(open(S+'probeEK/cols.pkl','rb')); H=collections.defaultdict(list)
for x in cols: H['Brahms' if x['pl']=='brahms' else 'Litolff',x['where'],x['t'],x['p'][2]].append(x)
G=collections.defaultdict(list)
for r in A:
    if r.get('stack') and r['his'] is not None: G[r['pub'],r['pg'],tuple(round(float(v)) for v in r['body']['e'])].append(r)
c=collections.Counter(); out=[]
for k,rs in G.items():
    r=rs[0]; Z=r['stack']; st=int(r['s'].split('/')[3]); h=H[r['pub'],r['where'],r['t'],st]; his=sorted({x['his'] for x in h}); sh=rs[0]['his']-rs[0]['ours']
    ours=sorted({x['h']['pos'] for x in h if x['h'] and x['h']['pos'] is not None})
    # a clef he hears otherwise shifts both; compare only where the count's own frame is ours
    if None in Z:
        c[r['pub'],'stack, a head not counted']+=1; kind='silent'
    else:
        fr=[q for q in rs if q['base'][0] is not None and q['base'][0]!=q['ours']]
        lo=[z for z in Z if z not in his]; gain=[z for z in Z if z in his and z not in ours]
        kind='ALL HIS' if not lo else ('other frame' if fr else 'NOT HIS'); c[r['pub'],'stack, every head at a place of his chord' if not lo else 'stack, '+kind]+=1
        if gain: c[r['pub'],'notes of his not written there today, now read']+=len(gain); kind+=' GAIN'
        wr=[o for o in ours if o not in his and any(abs(o-z)<=1 for z in Z)]
    if kind not in('ALL HIS',) : out.append((r['pub'][:3],r['where'],r['t'],kind,'ink',Z,'his',his,'ours',ours,'boxes',r['nbox'],r['cnt'][1],r['s'],[q['base'][0] for q in rs]))
for k,v in sorted(c.items()): print(*k,v)
for o in sorted(out,key=str): print('  ',*o)
