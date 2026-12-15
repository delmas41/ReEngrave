import pickle,collections,random,sys
sys.path.insert(0,'.')
from classify import UNIT, overl
from sheet import page
from PIL import Image, ImageDraw, ImageFont
rows=pickle.load(open('fl_final.pkl','rb'))
F=ImageFont.truetype('/System/Library/Fonts/Helvetica.ttc',34)
out=[]; S=collections.Counter(); A=collections.Counter()
for pl,pg in (('litolff',2),('litolff',3),('brahms',1)):
    u=UNIT[pl]; C=pickle.load(open('ink_%s_%d.pkl'%(pl,pg),'rb'))['comps']
    Rs=[r['R'] for r in rows if r['plate']==pl and r['page']==pg and r['R'] and r['cat'] in ('i','ii','iv','iv?')]
    for c in C:
        if c['sp2']<0.12: continue
        w=(c['box'][2]-c['box'][0])/u; h=(c['box'][3]-c['box'][1])/u
        if (w<=0.45 and h>=1.5) or (h<=0.45 and w>=2.5): kind='line remnant (barline/stem/staff-line piece)'
        else: kind='mark-sized'
        c['plate'],c['page'],c['shape']=pl,pg,kind
        c['truth']=any(overl(c['box'],R) for R in Rs)
        S[(pl,pg,kind,c['truth'])]+=1; A[(pl,pg,kind)]+=c['sp2']; out.append(c)
for k,v in sorted(S.items()): print(k,v)
for k,v in sorted(A.items()): print(k,round(v,1))
cand=[c for c in out if c['shape']=='mark-sized' and not c['truth']]
print('mark-sized, no truth item:',len(cand), collections.Counter(c['status'] for c in cand))
random.seed(2524); smp=random.sample(cand,24)
T=[]
for i,c in enumerate(smp,1):
    u=UNIT[c['plate']]; b=c['box']; cx,cy=(b[0]+b[2])/2,(b[1]+b[3])/2
    x0,y0=int(cx-6*u),int(cy-5*u); im=page(c['plate'],c['page']).crop((x0,y0,int(cx+6*u),int(cy+5*u))).copy(); d=ImageDraw.Draw(im)
    d.rectangle([b[0]-x0-2,b[1]-y0-2,b[2]-x0+2,b[3]-y0+2],outline=(230,0,0),width=2)
    im=im.resize((420,int(420*im.height/im.width))); t=Image.new('RGB',(420,im.height+40),'white'); t.paste(im,(0,40))
    ImageDraw.Draw(t).text((4,0),'%d'%i,fill=(0,120,0),font=F); ImageDraw.Draw(t).text((70,10),'%s p%d %s %.2f sp2'%(c['plate'][:3],c['page'],c['status'],c['sp2']),fill=(0,0,0))
    T.append(t)
W=Image.new('RGB',(6*424,4*(T[0].height+4)),'white')
for i,t in enumerate(T): W.paste(t,((i%6)*424,(i//6)*(T[0].height+4)))
W.save('sh/ink24.png'); pickle.dump(smp,open('ink24.pkl','wb'))
