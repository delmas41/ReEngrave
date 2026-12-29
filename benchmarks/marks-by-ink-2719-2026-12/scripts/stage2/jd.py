import json,glob,collections,re
L='/private/tmp/claude-501/s/939606582134/scratchpad/l2719/truth/'
c=collections.Counter()
for f in sorted(glob.glob(L+'judged.*.on.json')):
    b=json.load(open(f.replace('.on.','.base.'))); o=json.load(open(f)); n=re.search(r'judged\.(.*)\.on',f).group(1)
    A,B=b['tiles'],o['tiles']; A=A if isinstance(A,list) else list(A.values()); B=B if isinstance(B,list) else list(B.values()); assert len(A)==len(B)
    k=lambda t:t.get('outcome') or t.get('result') or t.get('verdict') or t.get('status'); d=[(x,y) for x,y in zip(A,B) if k(x)!=k(y)]
    print(n,'tiles',len(A),dict(collections.Counter(map(k,B))),'moved',len(d))
    for x,y in d: c[(k(x),k(y))]+=1; print('   ',k(x),'->',k(y),str(y)[:260])
print(dict(c))
