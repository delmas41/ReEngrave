import re,json,sys,collections
sys.path.insert(0,'/Users/seanjohnson/Desktop/ReEngrave/.claude/worktrees/agent-a06c27483d230f212')
from tools.omr.staged import cross_staff_letters as C
d=sys.argv[1]
on=open(d+'/on.traced.musicxml').read(); off=open(d+'/off.traced.musicxml').read()
S=set()
for m in re.finditer(r'<note[^>]*rg="([^"]+)"[^>]*>.*?</note>',on,re.S):
    if 'cross_staff_letter_clash' in m.group(0): S.add(m.group(1))
names=dict(re.findall(r'<score-part id="(P\d+)">\s*<part-name>([^<]*)<',off))
parts=re.findall(r'(<part id="(P\d+)">.*?</part>)',off,re.S)
pn=[names[p] for _,p in parts]
notes=[C._notes_of_part(x.replace(' rg="',' %s="'%C.STAMP)) for x,_ in parts]
# replicate clashes, recording witness glyphs
by_bar=collections.defaultdict(list)
for i,ns in enumerate(notes):
    for n in ns: by_bar[n['bar']].append((i,n))
out=[]
for bar,ns in by_bar.items():
    keys=collections.Counter(n['fifths'] for _,n in ns if n['fifths'] is not None)
    if not keys: continue
    ref=keys.most_common(1)[0][0]; use=[]
    for i,n in ns:
        if n['fifths'] is None or (n['fifths']==0 and ref!=0): continue
        if ref==0 and C._NO_CROOK_FROM_KEY.search(pn[i]): continue
        dd=n['fifths']-ref; st=C._STEPS.index(n['step'])
        use.append((i,n,(st-4*dd)%7,(C._PC[st]+n['alter']-7*dd)%12))
    for i,n,l,pc in use:
        if n['glyph'] not in S: continue
        w=[(j,m) for j,m,lm,pm in use if j!=i and lm==l and pm!=pc and m['t0']<n['t1'] and n['t0']<m['t1']]
        out.append(dict(g=n['glyph'],part=pn[i],w=[(pn[j],m['glyph'],C._spell(m['step'],m['alter'],m['octave'])) for j,m in w],
              written=C._spell(n['step'],n['alter'],n['octave']),narrow=any(m['glyph'] not in S for j,m in w),bar=bar))
json.dump(out,open(d+'/pairs.json','w'))
c=collections.Counter(); cn=collections.Counter()
for o in out:
    p=o['g'].split('/')[1]; c[p]+=1; cn[p]+=o['narrow']
print('all',dict(sorted(c.items(),key=lambda t:int(t[0])))); print('narrow',dict(sorted(cn.items(),key=lambda t:int(t[0]))))
