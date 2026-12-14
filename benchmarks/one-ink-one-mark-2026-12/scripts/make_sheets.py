import json,random,collections,sys,os
import census as CE
from sheet import tiles,SC
PAGES=[('brahms','brahms-keyed/9b7f9b7e5316',1,'S'),('litolff','litolff-keyed/a273c3771687',2,'S'),('litolff','litolff-keyed/a273c3771687',3,'S')]
PAGES+=[('litolff','litolff-keyed/a1b25fbae06f',p,'F') for p in (1,4,6,8,9,10,11,16)]+[('brahms','brahms-keyed/b28c9e88c183',p,'F') for p in (0,4,5,8,12,14,19,25)]
SKIP=('barline>','bracket>','clef>','key_signature>','leading_column>','meter>head','dot>','beam>','articulation>','accidental>','whole_rest>')
OUTD=sys.argv[1]; os.makedirs(OUTD,exist_ok=True)
pool=collections.defaultdict(list); counts=collections.Counter()
for plate,sl,pg,tag in PAGES:
    by,strokes,comp,claims,marks=CE.census(sl,pg)
    M={m[1]:m for m in marks}
    rows=json.load(open(SC+'c_%s%d.json'%(plate[0],pg)))
    for r in rows:
        p=r['pair']
        if p.startswith(SKIP): continue
        counts[(p,tag,plate)]+=1
        h=M.get(r.get('head') or r['key'])
        c=dict(plate=plate,sl=sl,pg=pg,tag=tag,key=r['key'],label='%s p%d %s'%(plate[0].upper(),pg,'/'.join(r['key'].split('/')[2:])))
        if r['census'].startswith('C1'):
            hs=set(h[2]); cl=[st for k,st,s,rr in claims if k!='head' and st&hs]
            c.update(red=[r['box']],blue_strokes=sorted(set().union(*cl)) if cl else [])
        elif r['census'].startswith('C2'):
            c.update(blue=[r['box']],red=[M[x][3] for x in r['heads'] if x in M])
        elif r['census'].startswith('C5'):
            c.update(blue=[r['box']],red=[M[r['head']][3]])
        elif r['census'].startswith(('C3','C4')):
            cl=[st for k,st,s,rr in claims if p.startswith(k+'/') and st&set(h[2])]
            c.update(red=[r['box']],blue_strokes=sorted(set().union(*cl)) if cl else [])
        pool[p].append(c)
json.dump({'|'.join(k):v for k,v in counts.items()},open(OUTD+'/counts.json','w'),indent=0)
for k,v in sorted(counts.items()): print(k,v)
rnd=random.Random(2499)
keyf={}
for p,cs in pool.items():
    S=[c for c in cs if c['tag']=='S']; F=[c for c in cs if c['tag']=='F']
    pick=(S if len(S)<=10 else rnd.sample(S,10)); pick+=rnd.sample(F,min(len(F),10-len(pick)))
    keyf[p]=[c['label'] for c in pick]
    # group by page for rendering
    name=p.replace('>','_took_').replace('/','_on_').replace('~','_joined_')
    T=[]
    from PIL import Image
    parts=[]
    for (plate,sl,pg),grp in collections.OrderedDict(((c['plate'],c['sl'],c['pg']),None) for c in pick).items():
        pass
    # render each case on its own page image, then join
    imgs=[]
    for i,c in enumerate(pick):
        f=OUTD+'/_t.png'; tiles([c],c['plate'],c['pg'],c['sl'],f); imgs.append(Image.open(f).copy())
    if imgs:
        W=5*424; h=max(im.height-30 for im in imgs); S2=Image.new('RGB',(W,((len(imgs)+4)//5)*(h+4)+30),'white')
        from PIL import ImageDraw,ImageFont
        ImageDraw.Draw(S2).text((4,4),p+'   BLUE = first mark (claim / rest / dynamic box), RED = notehead box',fill=(0,0,0),font=ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc",18))
        for i,im in enumerate(imgs): S2.paste(im.crop((0,30,424,im.height)),((i%5)*424,30+(i//5)*(h+4)))
        S2.save(OUTD+'/%s.png'%name); print('sheet',name,len(imgs))
json.dump(keyf,open(OUTD+'/key.json','w'),indent=1)
