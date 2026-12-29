"""other marks' dots taken for a staccato: detector-boxed augmentation / repeat dots, fermatas, truth fermatas, rows of strokes, words"""
from marks import *; from refuse import text_at
from see import crop,sheet
R=pickle.load(open('run.pkl','rb')); F=pickle.load(open('fresh8.pkl','rb'))+pickle.load(open('fresh.pkl','rb')); T=[]
c=collections.defaultdict(collections.Counter); seen=collections.Counter()
def look(pl,p,qs,judged):
    d=prep(pl,p); sp=d['sp']; g=gather(pl,p); B=[(o['value'][0],o['detail']['bbox_page_px'],o.get('score') or 0) for o in g['glyph_box'] if o.get('value') and o['value'][0] in('augmentationDot','repeatDot','fermataAbove','fermataBelow') and (o.get('score') or 0)>=.4]
    B2=[]
    for b in B:
        if not any(b[0]==z[0] and abs(b[1][0]-z[1][0])<.4*sp and abs(b[1][1]-z[1][1])<.4*sp for z in B2): B2.append(b)
    for n,b,s in B2: seen[(pl,judged,n)]+=1
    for q in qs:
        for n,b,s in B2:
            if b[0]-2<=q['cx']<=b[2]+2 and b[1]-2<=q['cy']<=b[3]+2: c[(pl,judged,n)][q['v'] or 'unjudged']+=1; T.append(crop(pl,p,q['cx'],q['cy'],200,200,1.5,[(q['b'],(0,150,0))],'%s%d %s %.2f %s'%(pl[0],p,n[:7],s,q['v'][:6])))
        if q.get('row'): c[(pl,judged,'in a row')][q['v'] or 'unjudged']+=1
        w=text_at(q['cx'],q['cy'],dict(pl=pl,p=p)); 
        if w and not q.get('above'): c[(pl,judged,'inside a word')][q['v'] or 'unjudged']+=1
tf=0;tfs=0
for r in R:
    look(r[0],r[1],[q for _,q in r[3]],'judged'); tr=truth(r[0],r[1])[0]; acc={k for k,_ in r[3]}
    for kt in tr.get('fermata',{}): tf+=1; tfs+=(kt in acc)
for r in F: look(r[0],r[1],r[3],'unjudged')
for k in sorted(set(seen)|set(c)): print(k,'boxes',seen.get(k,'-'),'taken as staccato',dict(c.get(k,{})))
print('truth fermatas',tf,'whose note also got a staccato',tfs); sheet(T[:60],12,'ctl.png'); print(len(T))
