import mmap,re,json,pickle,collections,sys
D='/Users/seanjohnson/Desktop/ReEngrave/library/_shared-records/'; L='/private/tmp/claude-501/s/939606582134/scratchpad/l2719/'; out={}
for pl,f in(('lit','beethoven5-litolff-fullsize-mvt1-whole-20261226-night.record.json'),('bra','brahms1-breitkopf-mvt1-whole-20261226-night.record.json')):
    with open(D+f,'rb') as fh:
        m=mmap.mmap(fh.fileno(),0,access=mmap.ACCESS_READ); n=0; key=b'"notehead_is_not_a_notehead"'; i=m.find(key); c=collections.Counter(); first=None
        while i>=0:
            a=m.rfind(b'"subject"',max(0,i-400),i); s=m[max(0,i-400):i+500]
            if first is None: first=s
            sub=re.findall(rb'"subject":"(glyph/[^"]+)","quantity":$',m[max(0,i-300):i]); t=m[i:i+400]
            v=re.search(rb'"value":\s*(true|false|null)',t); o=re.search(rb'"outcome":\s*"(\w+)"',t); r=re.search(rb'"reason":\s*"([^"]*)"',t)
            c[(o and o[1],v and v[1])]+=1
            if o and v and o[1]==b'decided' and v[1]==b'true' and sub: out[(pl,sub[0 if a<0 else 0].decode())]=(r[1].decode() if r else '')
            i=m.find(key,i+10)
        print(pl,c); pass
pickle.dump(out,open(L+'refused.pkl','wb')); print(len(out),list(out.items())[:4])
