"""Rule D on WHOLE connected pieces: of the pieces of ink (staff lines out) a word's claim stands on, those `page_words.not_the_words` calls no part of the word
(they begin under the letters' feet, or over letters that carry no dot) are given back. Every READ direction_word claim, both arms, every page with a look."""
import os,sys,pickle,glob,numpy as np,cv2
os.environ['OMR_WORDS_READ_OFF_THE_UNTOUCHED_PAGE']='1'
from tools.omr.staged import page_words as PW
P='/Users/seanjohnson/Desktop/ReEngrave/library/_manager-reads-1231/probeEL/'
sys.path.insert(0,os.path.dirname(__file__))
UNDER_ONLY=len(sys.argv)>1 and sys.argv[1]=='under'
def under_the_feet(pieces):
    # `not_the_words`, its first clause alone (a mark that begins under the letters' feet), on pieces where a letter that runs into the staff or a slur
    # counts by the part of it the word's own strokes hold (the `2` of `a 2`, Brahms p25), never left out
    # tried and FAILED: "a letter begins above the feet of the highest piece" freed the seven letters of `Cresc.` on Litolff p8 (a taller mark stood over them)
    high=max(p[3]-p[1] for p in pieces); L=[p for p in pieces if 2*(p[3]-p[1])>=high]
    feet=float(np.median([p[3] for p in L])); most=float(np.median([p[1] for p in L])); deep=[p for p in L if 4*(p[3]-feet)>feet-most]
    gap=lambda p,q:max(p[0]-q[2],q[0]-p[2],p[1]-q[3],q[1]-p[3],0); out=[]
    for i,p in enumerate(pieces):
        a,b=sorted((p[2]-p[0],p[3]-p[1]))
        if p not in L and p[1]>=feet and (2*b<=3*a or all(gap(p,q)>=b for q in deep)): out.append(i)
    return out
tot={}; tiles=[]
for f in sorted(glob.glob(P+'*.looks.pkl')):
  n=os.path.basename(f).split('.')[0]; looks=pickle.load(open(f,'rb'))
  for arm in ('.off',''):
    k=pickle.load(open(P+n+arm+'.slim.pkl','rb'))
    for lk in looks:
        ps={}; marks=[]
        for r in k['observations']:
            if r['subject'].split('/')[1]!=str(lk.page): continue
            d=r.get('detail') or {}
            if r['quantity']=='page_stroke' and d.get('bbox_page_px'): ps[d['ordinal']]=d['bbox_page_px']
            if r['quantity']=='note_mark' and d.get('bbox_page_px'): marks.append((r['value'],d['standing'],d.get('reason'),d['bbox_page_px']))
        im=lk.ink(); s=lk.scale; m=(im>PW._DARK).astype(np.uint8); _n,lab,st,_=cv2.connectedComponentsWithStats(m,8)
        for r in k['observations']:
            d=r.get('detail') or {}
            if r['subject'].split('/')[1]!=str(lk.page) or r['quantity']!='claimed_area' or d.get('source')!='direction_word' or not d.get('text'): continue
            ids=[i for i in (d.get('own_ink') or {}).get('page_strokes') or () if i in ps]
            if not ids: continue
            tot[(arm or 'ON',n)]=tot.get((arm or 'ON',n),0)+1
            comp={}
            for i in ids:
                x0,y0,x1,y1=[v*s for v in ps[i]]
                w=lab[int(y0):int(np.ceil(y1))+1,int(x0):int(np.ceil(x1))+1]; v=w[w>0]
                if v.size: comp.setdefault(int(np.bincount(v).argmax()),[]).append(i)
            cs=list(comp); 
            if not cs: continue
            pcs=[[int(st[c][0]),int(st[c][1]),int(st[c][0]+st[c][2]),int(st[c][1]+st[c][3])] for c in cs]
            if UNDER_ONLY:
                part=lambda c:[int(min(ps[i][0] for i in comp[c])*s),int(min(ps[i][1] for i in comp[c])*s),int(max(ps[i][2] for i in comp[c])*s),int(max(ps[i][3] for i in comp[c])*s)]
                pcs=[q if q[3]-q[1]<2.4*PW.NORM else part(c) for q,c in zip(pcs,cs)]
            big=[p for p in pcs if p[3]-p[1]<2.4*PW.NORM]            # a piece far taller than a letter is another mark run into the word: not judged here
            if not big: continue
            for j in (under_the_feet(big) if UNDER_ONLY else PW.not_the_words(big,d['text'])):
                q=big[j]; c=cs[pcs.index(q)]; letters=[p for p in big if 2*(p[3]-p[1])>=max(t[3]-t[1] for t in big)]
                feet=float(np.median([p[3] for p in letters])); side='under' if UNDER_ONLY or q[1]>=feet else 'over'
                if UNDER_ONLY and side!='under': continue
                b=[round(v/s) for v in q]
                mk=[(v,a,e) for v,a,e,t in marks if t[0]<b[2] and t[2]>b[0] and t[1]<b[3] and t[3]>b[1]]
                print(arm or 'ON  ',n,lk.page,repr(d['text']),side,'freed',b,'%.2fx%.2f sp'%((q[2]-q[0])/PW.NORM,(q[3]-q[1])/PW.NORM),'marks',mk); tiles.append((n,lk.page,b,side,arm))
print({a:sum(v for (x,_),v in tot.items() if x==a) for a in('.off','ON')})
pickle.dump(tiles,open(P+'dot2.tiles.pkl','wb'))
