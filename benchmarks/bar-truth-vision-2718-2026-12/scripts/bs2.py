from bscore import *
import glob
key=pickle.load(open('blindkey2.pkl','rb')); ER=pickle.load(open('erased.pkl','rb')); ans={}
D='/Users/seanjohnson/.claude/projects/-Users-seanjohnson-Desktop-ReEngrave--claude-worktrees-weekly-planning-new-manager-e92ff2/0f0e8480-f27b-4a69-aacf-074c7f28d814/subagents/agent-%s.jsonl'
for c,a in(('a','a1da4d667cce9041d'),('c','acd4b00bb7576d233'),('d','aebf5d31e903a3509')):
    for l in open(D%a):
        r=json.loads(l); m=r.get('message') or {}
        if r.get('type')=='assistant':
            for x in (m.get('content') or []):
                if x.get('type')=='text':
                    f=re.findall(r'\d\d \| notes=\d+ \| staccato=[\d,a-z]+',x['text'])
                    if len(f)==36: ans[c]='\n'.join(f)
json.dump(ans,open('ans2.json','w'))
tab=collections.Counter()
for c in ans:
    for line in ans[c].splitlines():
        a=[x.strip() for x in line.split('|')]; n=int(a[0]); cl,k=key[(c,n)]; j=JD[k]; no=[round(x,3) for x in notes(j['ev'])]; s={round(float(m.split('@')[1]),3) for m in st(j)}
        v=a[2].split('=')[1]; got=set() if v=='none' else {int(x) for x in v.split(',')}; idx={i+1 for i,x in enumerate(no) if x in s}
        er=set()
        if cl=='E': er={no.index(round(ER[k][1],3))+1}
        vis=idx-er if c!='d' else idx
        tab[(c,cl,'bars')]+=1;tab[(c,cl,'visible')]+=len(vis);tab[(c,cl,'found')]+=len(vis&got);tab[(c,cl,'missed')]+=len(vis-got);tab[(c,cl,'invented')]+=len(got-idx)
        if er: tab[(c,cl,'filled in the painted-out dot')]+=len(er&got)
        if vis!=got: print(c,cl,k,j['bar'],j['name'],'visible',sorted(vis),'got',sorted(got),'erased',er if c!='d' else '',j['ev'],'|',j['m'])
for c in 'acd':
    for q in('G1','G2','E','N'): print(c,q,{x[2]:v for x,v in tab.items() if x[:2]==(c,q)})
    print(c,'ALL',{w:sum(v for x,v in tab.items() if x[0]==c and x[2]==w) for w in('visible','found','missed','invented')})
