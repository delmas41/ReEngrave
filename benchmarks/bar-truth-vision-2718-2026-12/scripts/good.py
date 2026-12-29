import json,re,subprocess,collections,sys,importlib.util as iu,os,pathlib
W='/Users/seanjohnson/Desktop/ReEngrave/.claude/worktrees/agent-a73064c71471e51e2'
D='benchmarks/bar-truth-2026-12'
sp=iu.spec_from_file_location('fill','bt_fill.py');F=iu.module_from_spec(sp);sp.loader.exec_module(F)
ED={'brahms':'imslp317803','litolff':'imslp984073'}
_c={}
def at(commit,page):
    k=(commit,page)
    if k not in _c:
        r=subprocess.run(['git','-C',W,'show','%s:%s/filled/%s.txt'%(commit,D,page)],capture_output=True,text=True)
        p='/tmp_%s'%page
        fn='ver_%s_%s.txt'%(commit,page); open(fn,'w').write(r.stdout)
        try:_c[k]=F.parse_file(fn)
        except Exception as e: print('parse',k,e); _c[k]={}
        os.remove(fn)
    return _c[k]
DYN={'p','pp','ppp','f','ff','fff','mf','mp','sf','sfz','fp','fz','rf','rfz','piu-f','piu-p'}
def kind(m):
    m0=m
    if m in('staccato',):return 'staccato'
    if m=='staccatissimo':return 'staccatissimo'
    if m in('accent','marcato','tenuto'):return m
    if m.startswith('slur') or m.startswith('arc'):return 'slur'
    if 'hairpin' in m:return 'hairpin'
    if m in DYN:return 'dynamic'
    if m.startswith('fermata'):return 'fermata'
    if 'clef' in m or m.startswith('key'):return 'clef'
    if m.startswith('grace') or m=='tr':return 'grace/tr'
    return 'word'
def marks(s):
    c=collections.Counter()
    for m,t in F.parse_marks(s or ''):
        k=kind(m)
        if k=='slur' and not ('start' in m): continue   # count a slur once by its start
        if k=='hairpin' and ('cont' in m or 'stop' in m): continue
        c[(k,m if k not in('staccato',) else 'staccato',t)]+=1
    return c
def ties(ev):
    c=collections.Counter()
    try: vs=F.parse_bar(ev)
    except Exception: return c
    for vi,v in enumerate(vs):
        t=0
        for e in v:
            for p in e['pitches']:
                if p['tie']: c[('tie',p['step']+str(p['octave']),round(t,3))]+=1
            t+=e['dur_q'] or 0
    return c
PAGES=['litolff-p2','brahms-p1','litolff-p3','litolff-p4','litolff-p6','brahms-p4','litolff-p8','litolff-p9','litolff-p10','brahms-p5','brahms-p14','brahms-p25','brahms-p19']
def load():
    out=[]
    for page in PAGES:
        pl,pn=page.split('-p')
        T=json.load(open('%s/data/hand-truth/bars/%s/%s.json'%(W,ED[pl],pn)))['bars']
        ans=[json.loads(l) for l in open('answers/%s.jsonl'%page)]
        first={}
        for a in ans:
            k=(a['place']['system'],a['place']['staff'],a['place']['cell']); first.setdefault(k,a)
        draft={}
        if os.path.exists('filled/%s.draft.txt'%page): draft=F.parse_file('filled/%s.draft.txt'%page)
        for b in T:
            p=b['place'];k=(p['system'],p['staff'],p['cell'])
            a=first.get(k)
            if not a: continue
            m=re.search(r'\b([0-9a-f]{9})\b',a['sheets'])
            sent=at(m.group(1),page) if m else {}
            s=sent.get((p['staff'],int(re.sub(r'\D','',p['bar'])))) if sent else None
            out.append(dict(page=page,place=p,truth=b,sent=s,ans=a,mk='marks' in b['kinds_complete']))
    return out
if __name__=='__main__':
    R=load()
    for page in PAGES:
        rr=[r for r in R if r['page']==page]
        ns=sum(r['sent'] is None for r in rr)
        tab=collections.defaultdict(lambda:[0,0,0])
        for r in rr:
            if r['sent'] is None: continue
            if r['mk']:
                A=marks(r['sent']['marks']);B=marks(r['truth']['marks'])
            else: A=B=collections.Counter()
            A=A+ties(r['sent']['events']);B=B+ties(r['truth']['events'])
            for k in set(A)|set(B):
                h=min(A[k],B[k]);tab[k[0]][0]+=h;tab[k[0]][1]+=A[k]-h;tab[k[0]][2]+=B[k]-h
        print(page,'bars',len(rr),'no sent',ns,'marks judged',sum(r['mk'] for r in rr)); print('    ',' | '.join('%s %d/%d/%d'%(k,*v) for k,v in sorted(tab.items())))
