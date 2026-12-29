from blind import *
import json
def score(key,ans,DIS=()):
    tab=collections.Counter(); bad=[]
    for c in ans:
        for line in ans[c].strip().splitlines():
            a=[x.strip() for x in line.split('|')]; n=int(a[0]); cl,k=key[(c,n)]; j=JD[k]
            no=[round(x,3) for x in notes(j['ev'])]; s={round(float(m.split('@')[1]),3) for m in st(j)}
            v=a[2].split('=')[1]; got=set() if v=='none' else {int(x) for x in v.split(',')}
            nn=int(a[1].split('=')[1]); idx={i+1 for i,x in enumerate(no) if x in s}
            un={i+1 for i,x in enumerate(no) if TR.get(k,{}).get(x,{}).get('verdict')=='unread'}
            for pl in(k[0],):
                tab[(c,cl,pl,'printed')]+=len(idx); tab[(c,cl,pl,'found')]+=len(idx&got); tab[(c,cl,pl,'missed')]+=len(idx-got); tab[(c,cl,pl,'invented')]+=len(got-idx); tab[(c,cl,pl,'lost by us')]+=len(un); tab[(c,cl,pl,'lost by us, found')]+=len(un&got); tab[(c,cl,pl,'bars')]+=1
            if idx!=got or nn!=len(no): bad.append((c,n,k,j['bar'],j['name'],'his',sorted(idx),'got',sorted(got),'notes',len(no),nn,j['ev'],j['m']))
    return tab,bad
def show(tab,bad):
    for c in 'abcd':
        for q in('A','B','C'):
            for pl in('bra','lit'):
                d={x[3]:v for x,v in tab.items() if x[:3]==(c,q,pl)}
                if d: print(c,q,pl,d)
        print(c,'ALL',{w:sum(v for x,v in tab.items() if x[0]==c and x[3]==w) for w in('bars','printed','found','missed','invented','lost by us','lost by us, found')})
    for b in bad: print(b)
if __name__=='__main__':
    L=[l for l in open('/Users/seanjohnson/.claude/projects/-Users-seanjohnson-Desktop-ReEngrave--claude-worktrees-weekly-planning-new-manager-e92ff2/0f0e8480-f27b-4a69-aacf-074c7f28d814/subagents/agent-a73064c71471e51e2.jsonl') if 'Subagent hand-back' in l]
    ans={}
    for l in L:
        s=json.dumps(json.loads(l)); 
        for i,a in(('a','a1da4d667cce9041d'),('b','a14821f016ca21a7f'),('c','acd4b00bb7576d233'),('d','aebf5d31e903a3509')):
            if 'agentId: '+a in s and i not in ans:
                e=s.index('agentId: '+a); b=s.rindex('The report follows:',0,e); ans[i]='\n'.join(re.findall(r'\d\d \| notes=\d+ \| staccato=[\d,a-z]+',s[b:e]))
    print({k:len(v.splitlines()) for k,v in ans.items()}); json.dump(ans,open('ans1.json','w')); show(*score(pickle.load(open('blindkey.pkl','rb')),ans))
