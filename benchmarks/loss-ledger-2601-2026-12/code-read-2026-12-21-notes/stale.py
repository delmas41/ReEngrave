import re,json,os
S='/private/tmp/claude-501/s/939606582134/scratchpad/code-read-1221'
R=json.load(open(S+'/res.json'))
pat=re.compile(r'(default(?:s)?[ ,:=\-]*(?:is |to |stays |=)?\s*\**`?(OFF|ON)\b|\(default (off|on)\)|\b(off|on) by default|since [0-9-]+ \((off|on)\)|default is (off|on))',re.I)
name=re.compile(r'OMR_[A-Z0-9_]+')
out=[]
for d,_,fs in os.walk('tools/omr/staged'):
    if '__pycache__' in d: continue
    for f in fs:
        if not f.endswith('.py'): continue
        p=os.path.join(d,f);L=open(p).read().splitlines()
        for i,line in enumerate(L):
            for m in pat.finditer(line):
                txt=m.group(0).lower()
                st='OFF' if 'off' in txt else 'ON'
                if 'default' in txt and re.search(r'default[^a-z]*(on)\b',txt) : st='ON'
                if 'default' in txt and re.search(r'default[^a-z]*(off)\b',txt): st='OFF'
                # names: same line within 120 chars before; else previous 2 lines
                nm=[n for n in name.findall(line[:m.end()+30])]
                near=[]
                if nm: near=[nm[-1]] if True else nm
                else:
                    for j in (i-1,i-2,i-3):
                        if j>=0:
                            ns=name.findall(L[j])
                            if ns: near=[ns[-1]];break
                out.append((p,i+1,st,near[0] if near else None,line.strip()[:170],R.get(near[0]) if near else None))
json.dump(out,open(S+'/stale_all.json','w'))
print(len(out))
dis=[o for o in out if o[3] and o[5] in ('ON','OFF') and o[5]!=o[2]]
print(len(dis))
for o in dis: print(o[0].replace('tools/omr/staged/',''),o[1],o[2],o[3],o[5],'|',o[4][:130])
