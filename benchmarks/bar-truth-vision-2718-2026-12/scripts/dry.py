"""DRY RUN (a count): a staccato looked for at the head end, or past the stem end, of every WRITTEN note, from ink alone."""
import pickle,collections,sys,numpy as np
from fractions import Fraction
from ink import *
from look1 import rows,H
TR=collections.defaultdict(dict)   # truth staccatos by (pl,p,key)->{t:row}
for r in rows:
    if r['verdict']!='wrong' and r['t'] is not None: TR[(r['pl'],r['p'])+r['key']][round(float(r['t']),3)]=r
def events(pl,p):
    """written notes of one staff that stand in one column at one onset = one event"""
    g=staves(pl,p)[2]
    hi={o['subject']:o['detail'].get('page_box') for o in g['head_ink'] if o.get('detail')}
    ev=[]
    for k,hs in H.items():
        if k[:2]!=(pl,p): continue
        d=collections.defaultdict(list)
        for h in hs:
            if h['kind']=='note' and h.get('box') and h['onset'] is not None: d[round(float(Fraction(h['onset'])),3)].append(hi.get(h['rg']) or h['box'])
        for t,bs in d.items():
            ev.append(dict(k=k,t=t,x0=min(b[0] for b in bs),x1=max(b[2] for b in bs),T=min(b[1] for b in bs),B=max(b[3] for b in bs),X=float(np.median([(b[0]+b[2])/2 for b in bs])),n=len(bs)))
    # heads we saw and did not write: they own their dots too
    wr={h['rg'] for k,hs in H.items() if k[:2]==(pl,p) for h in hs if h.get('rg')}
    oth=[o['detail']['bbox_page_px'] for o in g['glyph_box'] if 'value' in o and o['value'][0].startswith('notehead') and o['subject'] not in wr and (o.get('score') or 0)>.4]
    return ev,oth
def lifted(pl,p):
    im=page(pl,p); bw=(im<150).astype(np.uint8); st,_,_=staves(pl,p); sp=pieces(pl,p)['sp']; nl,_=lift(bw,st,sp); return bw,nl,sp
def stem_tip(nl,e,sp,up):
    """the far end of a stem standing at this column's left or right edge, walked in ink from the head"""
    H_,W=nl.shape; best=None
    for x in list(range(int(e['x0'])-3,int(e['x0'])+7))+list(range(int(e['x1'])-7,int(e['x1'])+4)):
        if not 0<=x<W: continue
        y=int(e['T'] if up else e['B']); y+= int(.35*sp) if up else -int(.35*sp)
        gap=0; s=-1 if up else 1; last=y
        while 0<y<H_-1 and gap<=int(.25*sp):
            if nl[y,x]: last=y;gap=0
            else: gap+=1
            y+=s
        L=((e['T']-last) if up else (last-e['B']))/sp
        if L>1.0 and (best is None or L>best[0]): best=(L,last)
    return best and best[1]
def shape(nl,q):
    x0,y0,x1,y1=q['b']; m=nl[y0:y1,x0:x1]; n=max(2,(y1-y0)//3); top=m[:n].sum(1).mean();bot=m[-n:].sum(1).mean()
    return top/max(bot,.5)
def own(nl,q,sp,r=.32):
    """clear paper left and right of it: how much other ink stands within r spaces at its own height"""
    x0,y0,x1,y1=q['b']; R=int(r*sp); m=nl[y0:y1,max(0,x0-R):x1+R].copy(); a=x0-max(0,x0-R); m[:,a:a+x1-x0]=0
    return m.sum()/sp/sp
def comps(nl):
    n,lab,sta,cen=cv2.connectedComponentsWithStats(nl,connectivity=8); return lab,sta
def fermata(lab,sta,q,sp):
    """an arch standing over (or under) the dot, its middle over the dot"""
    x=int(q['cx']); 
    for s in(-1,1):
        y=int(q['cy']+s*.45*sp)
        for d in range(int(1.6*sp)):
            Y=y+s*d
            if not 0<=Y<lab.shape[0]: break
            l=lab[Y,x]
            if l:
                X,Y0,w,h,a=sta[l]
                if 2.3<=w/sp<=3.9 and 1.05<=h/sp<=2.2 and abs(X+w/2-q['cx'])<.4*sp and a/(w*h)<.45: return True
                break
    return False
def cut_end(bw,nl,q,sp,th):
    """the piece stands on a staff line, and the line swells away from it on one side: the end of a slur or tie running along the line"""
    x0,y0,x1,y1=q['b'];T=th*sp;R=int(.55*sp);ya=max(0,int(y0-.25*sp));yb=int(y1+.25*sp)
    if x0-R-4<0 or x1+R+4>=bw.shape[1]: return False
    # is there a lifted line touching it: line ink in the columns beside it at its rows
    for s in(-1,1):
        cols=range(x0-R,x0-1) if s<0 else range(x1+1,x1+R)
        th_=[];ln=0
        for x in cols:
            c=bw[ya:yb,x]; 
            if not c.any(): th_.append(0);continue
            # longest run
            d=np.diff(np.concatenate([[0],c,[0]]).astype(int));u=np.nonzero(d==1)[0];v=np.nonzero(d==-1)[0]; th_.append((v-u).max())
        t=np.array(th_)
        if (t>0).mean()>.9 and np.mean(t[t>0])>=1.3*T: return True
    return False
def full_stop(lab,sta,q,sp):
    """a letter stands close before it, its foot level with the dot"""
    x0,y0,x1,y1=q['b']; z=lab[y0:y1,max(0,x0-int(.75*sp)):x0-1]
    for l in np.unique(z):
        if not l: continue
        X,Y,w,h,a=sta[l]
        if .7<=h/sp<=2.2 and .3<=w/sp<=2.0 and abs((Y+h)-y1)<.3*sp: return True
    return False
def claims(pl,p):
    g=staves(pl,p)[2]
    W=[o['detail']['bbox_page_px'] for q in('direction_word','dynamic_page_read') for o in g.get(q,[]) if o.get('value') and o.get('detail') and o['detail'].get('bbox_page_px')]
    A=[o['detail'] for o in g.get('page_arc',[]) if o.get('detail') and o['detail'].get('points') and o['detail'].get('width_spaces',0)>=1.6 and o['detail'].get('sagitta_spaces',0)>=.12]
    return W,A
def claimed(q,W,A,sp):
    x,y=q['cx'],q['cy']
    for b in W:
        if b[0]<x<b[2]+(.4*sp if y>b[3]-.6*sp and b[2]-b[0]>3.5*sp else 0) and b[1]<y<b[3]+.1*sp: return 'word or dynamic'
    for a in A:
        b=a['bbox_page_px']
        if not(b[0]-.3*sp<x<b[2]+.3*sp and b[1]-.5*sp<y<b[3]+.5*sp): continue
        P=np.array(a['points']); i=np.argmin(np.hypot(P[:,0]-x,P[:,1]-y))
        # the arc's own line passes THROUGH the piece: its nearest points lie inside the piece
        if ((P[:,0]>q['b'][0]-1)&(P[:,0]<q['b'][2]+1)&(P[:,1]>q['b'][1]-1)&(P[:,1]<q['b'][3]+1)).any(): return 'slur'
    return None
def run(pl,p,P,ret=False):
    bw,nl,sp=lifted(pl,p); pc=pieces(pl,p)['P']; th=pieces(pl,p)['th']; lab,sta=comps(nl); ev,oth=events(pl,p)
    for e in ev: e['U']=stem_tip(nl,e,sp,True);e['D']=stem_tip(nl,e,sp,False)
    out={}
    # the page's own dot: round pieces just off the head end
    cand=[]; Wd,Ar=claims(pl,p)
    for q in pc:
        if q['fill']<P['fill'] or q['w']<.2 or q['h']<.2: continue
        best=None
        for e in ev:
            dx=(q['cx']-e['X'])/sp
            if abs(dx)>P['dx']: continue
            for up in(True,False):
                edge=e['T'] if up else e['B']; tip=e['U'] if up else e['D']
                gap=((edge-q['b'][3]) if up else (q['b'][1]-edge))/sp
                tg=None if tip is None else ((tip-q['b'][3]) if up else (q['b'][1]-tip))/sp
                if tip is None and -.05<=gap<=P['gap']: z=('head',gap)
                elif tip is not None and -.05<=tg<=P['tip']: z=('tip',tg)
                elif tip is not None and 0<=gap<=P['gap'] : z=('head',gap+.01)
                elif tip is not None and gap>P['gap'] and tg<-.05: z=('stem',gap+.01)   # beside the stem, between head and stem end
                else: continue
                if best is None or z[1]<best[1]: best=(z[0],z[1],e,up,dx)
        if not best: continue
        # a nearer head we did not write
        X=q['cx']; near=min([((b[1]-q['b'][3]) if q['cy']<b[1] else (q['b'][1]-b[3]))/sp for b in oth if abs((b[0]+b[2])/2-X)<.45*sp and not b[1]<q['cy']<b[3]] or [9])
        if -0.2<near<best[1]-.05: continue
        q=dict(q,zone=best[0],gap=best[1],e=best[2],up=best[3],dx=best[4],tap=shape(nl,q),side=own(nl,q,sp)); cand.append(q)
    rd=[q for q in cand if .7<q['w']/q['h']<1.4 and .25<q['h']<.6 and q['zone']=='head']
    size=(float(np.median([q['w'] for q in rd])),float(np.median([q['h'] for q in rd]))) if rd else (.42,.42)
    for q in cand:
        rw,rh=q['w']/size[0],q['h']/size[1]
        dot=.68<=rw<=1.42 and .68<=rh<=1.42 and .68<=q['w']/q['h']<=1.45 and q['fill']>=.62
        tp=q['tap'] if q['up'] else 1/max(q['tap'],1e-3)
        wed=.30<=q['w']<=.72 and .5<=q['h']<=1.1 and tp>=1.25 and q['fill']>=.55
        # a dot that has kept a crumb of the staff line it stands on
        if not dot and not wed: dot=.68<=rw<=1.45 and rh<=2.1 and rh>=.68 and q['fill']>=.58 and q['h']>=q['w']*.6
        q['kind']='dot' if dot else 'wedge' if wed else None
        if not q['kind'] or q['side']>P['side']: continue
        k=(q['e']['k'],q['e']['t']); 
        why='fermata' if fermata(lab,sta,q,sp) else 'cut end' if cut_end(bw,nl,q,sp,th) else 'full stop' if full_stop(lab,sta,q,sp) else claimed(q,Wd,Ar,sp)
        if why and why not in P.get('off',()): q['why']=why; REF[(pl,why,TR.get(k[0],{}).get(k[1],{}).get('verdict','none'))]+=1; continue
        if k not in out or out[k]['gap']>q['gap']: out[k]=q
    return out,size,ev,cand
JD=pickle.load(open('judged.pkl','rb'))
REF=collections.Counter()
P0=dict(fill=.55,dx=.38,gap=1.1,tip=1.3,side=.05)
if __name__=='__main__':
    P=dict(P0); 
    tot=collections.Counter(); keep={}
    for pl,p in PG:
        o,size,ev,cand=run(pl,p,P); c=collections.Counter(); seen=set()
        for (k,t),q in o.items():
            r=TR.get(k,{}).get(t)
            if r is None and not JD.get(k,{}).get('marks'): c['not judged']+=1; q['v']='nj'
            elif r is None: c['extra']+=1; q['v']='extra'
            else: c['reads '+r['verdict']]+=1; q['v']=r['verdict']; seen.add((k,t))
        for k,d in TR.items():
            if k[:2]==(pl,p):
                for t,r in d.items(): c['all '+r['verdict']]+=1
        keep[(pl,p)]=o; print(pl,p,'dot size %.2f x %.2f'%size,dict(c),flush=True)
        for k,v in c.items(): tot[(pl,k)]+=v
    print(dict(tot)); print(dict(REF)); pickle.dump(keep,open('dry.pkl','wb'))
