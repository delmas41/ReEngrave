"""the whole design on the truth pages. usage: design.py [cut]"""
import sys,pickle,collections,json
from score2 import *
import shape2,cv2,numpy as np
from shape import ncc,NORM
A=pickle.load(open(L+'/r2/res/V_R_tile100.pkl','rb'))['R']; T_=pickle.load(open(L+'/r2/res/T_R_full50.pkl','rb'))['R']; SH=pickle.load(open(L+'/r2/shape4.pkl','rb'))
try: SB=pickle.load(open(L+'/r2/sbox.pkl','rb'))
except Exception: SB={}
al={'dimin':'dim','basso':'bassi'}; g=lambda k:al.get(k,k)
def letters_beside(pl,p,h):
    """a letter-sized piece of ink standing against the fitted word, on its line (not a barline or stem, not a full stop): the mold fits only part of a printed word"""
    im,s=PG[pl,p]; x0,y0,x1,y1=[int(v*s) for v in h['b']]; hh=y1-y0; r=int(.33*NORM); out=[]
    Y0,Y1=max(0,y0-3),y1+4; X0=max(0,x0-int(2*NORM)); m=(im[Y0:Y1,X0:x1+int(2*NORM)]>90).astype(np.uint8); n,lab,st,_=cv2.connectedComponentsWithStats(m,8)
    for i in range(1,n):
        a,b,w,hgt,ar=st[i]; a+=X0; b+=Y0
        if not .45*NORM<=hgt<=1.9*NORM or not .3*NORM<=w<=1.9*NORM or ar<.22*w*hgt: continue
        if b<=Y0 or b+hgt>=Y1: continue
        if a>=x1-3 and a-x1<r or a<x1-3 and a+w>x1+.3*NORM: out.append('R')
        if a+w<=x0+3 and x0-(a+w)<r: out.append('L')
    return out
PG={}
def fits_size(pl,p,w,e):
    """a word's box is a word tall (never more than 3.4 spaces); a lone '1.' stands free: nothing runs out of its box"""
    sp=staves(pl,p)[0]['sp']; b=w['b']
    if (b[3]-b[1])/sp>5: return False
    if e==['1']:
        im,s=PG[pl,p]; x0,y0,x1,y1=[int(v*s) for v in b]; m=(im[max(0,y0-12):y1+12,max(0,x0-12):x1+12]>90).astype(np.uint8); n,lab,st,_=cv2.connectedComponentsWithStats(m,8); r=[i for i in np.unique(lab[12:12+y1-y0,12:12+x1-x0]) if i and (lab[12:12+y1-y0,12:12+x1-x0]==i).sum()>30]
        if any(st[i][0]<=5 or st[i][1]<=5 or st[i][1]+st[i][3]>=m.shape[0]-4 for i in r): return False
    return True
def words_for(pl,p,cut=.75,near_cut=.6,use=('exact','shape','near','second')):
    if (pl,p) not in PG: PG[pl,p]=shape2.page(pl,p,'N')
    sp=staves(pl,p)[0]['sp']; ws=join(A[pl,p],sp); res=[]; taken=[]
    if 'exact' in use:
        for w in ws:
            e=exact(w)
            if e and not left(pl,p,w) and fits_size(pl,p,w,e): res.append(dict(k=e,b=w['b'],how='exact')); 
        for w in join(T_[pl,p],sp):
            e=[q for q in exact(w) if len(q)>=4]
            if e and not left(pl,p,w) and fits_size(pl,p,w,e) and not any(ov(w['b'],r['b'])>.3 for r in res): res.append(dict(k=e,b=w['b'],how='exact2'))
    if 'shape' in use:
        for h in SH[pl,p]:
            if h['v']<cut or any(ov(h['b'],r['b'])>.4 and (set(map(g,r['k']))&{g(h['k'])} or True) for r in res): continue
            over_=[w for w in ws if ov(w['b'],h['b'])>.5 and len(fold(w['t']))>=4]
            # the text reader spells a different list word there -> two witnesses disagree -> nothing
            sp_=[c for w in over_ for c in WN.close_words(fold(w['t']),CUR)]
            if sp_ and g(h['k']) not in map(g,sp_): res.append(dict(k=[],b=h['b'],how='disagree',alt=(h['k'],sp_))); continue
            if letters_beside(pl,p,h) and not sp_ and h['k'] not in('piu','a2'): res.append(dict(k=[],b=h['b'],how='part?',alt=h['k'])); continue
            res.append(dict(k=[h['k']],b=[int(v) for v in h['b']],how='shape'))
    for i,w in enumerate(A[pl,p]):
        if left(pl,p,w) or any(ov(w['b'],r['b'])>.4 and r['k'] for r in res): continue
        f=fold(w['t']); c=[]
        if 'near' in use:
            c=WN.close_words(f,CUR) if len(f)>=4 else []
            hs=[h for h in SH[pl,p] if h['v']>=near_cut and ov(h['b'],w['b'])>.5]
            hs=[h for h in hs if g(h['k']) in map(g,c)]
            if hs: res.append(dict(k=[max(hs,key=lambda h:h['v'])['k']],b=w['b'],how='near+shape')); continue
        if 'second' in use and (pl,p,i) in SB:
            s,t=SB[pl,p,i]; x=set(exact(dict(t=str(s or '')))) ; y=set(exact(dict(t=str(t or '')))); z=set(map(g,c)); 
            k=[q for q in x if q in y or g(q) in z] or [q for q in y if g(q) in z]
            if k: res.append(dict(k=k,b=w['b'],how='second'))
    return res
def tally(use,cut=.8,pages=None,show=False):
    R={}; how=collections.Counter()
    for k in pages or PAGES:
        rs=words_for(*k,cut=cut,use=use); R[k]=[dict(t=' '.join(r['k']),b=r['b'],c=1,how=r['how']) for r in rs if r['k']]; how.update(r['how'] for r in rs)
        if show:
            for r in rs:
                if not r['k']: print('   refused',k,r)
    T,ex,per=evaluate(R,lambda w:[q for q in w['t'].split()] if w['t'] else [],pages); return T,ex,per,how,R
if __name__=='__main__':
    ST={(w['pl'],w['p'],w['id'],tuple(w['toks'])):w['st'] for w in W}
    for nm,use in(('Apple exact + Tesseract exact',('exact',)),('+ shapes slid over the page',('exact','shape')),('+ near spelling confirmed by shape',('exact','shape','near')),('+ second tool on what is left',('exact','shape','near','second')),('shapes alone',('shape',))):
        T,ex,per,how,R=tally(use); c=lambda P:'%d/%d'%(sum(v=='right' for k,v in per.items() if (k[0],k[1]) in P),sum((k[0],k[1]) in P for k in per))
        print('%-38s Brahms %d wrong %d | Litolff %d wrong %d | extras %d |'%(nm,T['bra','right'],T['bra','wrongword'],T['lit','right'],T['lit','wrongword'],len(ex)),'choose pages',c(CHOOSE),'other pages',c(set(PAGES)-CHOOSE),{s:'%d/%d'%(sum(v=='right' for k,v in per.items() if ST[k]==s),sum(1 for k in per if ST[k]==s)) for s in('ok','C','D','E','X')},dict(how))
        if nm[0]=='+' : print('     extras',[(e[0]+str(e[1]),e[2],e[3]['b'][:2],e[3]['how']) for e in ex],'wrong',[(k,[r['t']+'/'+r['how'] for r in R[k[0],k[1]] if ov(r['b'],next(w['box'] for w in W if (w['pl'],w['p'],w['id'],tuple(w['toks']))==k))>.4]) for k,v in per.items() if v=='wrongword'])
    print('STILL NOT RIGHT',[(k[0]+str(k[1]),k[2],' '.join(k[3]),ST[k],v,[w['t'] for w in A[k[0],k[1]] if ov(w['b'],next(q['box'] for q in W if (q['pl'],q['p'],q['id'],tuple(q['toks']))==k))>.5]) for k,v in tally(('exact','shape','near','second'))[2].items() if v!='right'])
