from s1 import *
S1=pickle.load(open('S1.pkl','rb'))
def show(tag,l):
    for r in l[:6]:
        li=r.get('li'); b=None
        if li: p=li['pts']; b=[int(p[:,0].min()),int(p[:,1].min()),int(p[:,0].max()),int(p[:,1].max())]
        print(tag,r['pub'],r['page'],r['read'],r['arc']['row'],b,r['why'][14:60],r['geo'],r['word'])
ans={'litolff':{1,2,3,5,7,8,9},'brahms':{1,4,5,14,19,25}}
on=[r for r in nw if r.get('li') and r['page'] in ans[r['pub']]]
show('B',[r for r in on if r['cause']=='B system edge half' and not joined(r) and r['geo']=='one tip only'])
show('A',[r for r in on if r['cause']=='A end note not in file'])
for c in ('C','D'):
    for r in S1:
        if r['cause'].startswith(c+' ') and r['page'] in ans[r['pub']]:
            a,b,_=r['pairAB']; show(c+':'+judge(r['read'],r['pub'],a,b),[r])
show('E2',[r for r in on if r['cause'].startswith('E2') and r.get('dup',0)<0.5 and r['geo']=='both, two notes'])
show('F',[r for r in on if r['cause'].startswith('F')])
