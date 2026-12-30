"""ROADMAP 2.722: the BUILT reader (tools/omr/staged/page_words.py) over saved readings of the pages, against the 257 printed words of Sean's 13
truth pages AND against the marks he wrote in each bar (staff and bar, not only the ink). usage: dry.py mac|free pool=all|truth|alone"""
import sys,json,pickle,glob,re,os,collections,time
import numpy as np,cv2
from tools.omr.staged import page_words as PW, bar_truth as BT
L='/private/tmp/claude-501/s/939606582134/scratchpad/l2716'; OUT='/private/tmp/claude-501/s/856574397030/scratchpad/l2722/r2'; os.makedirs(OUT,exist_ok=True)
arm,pool=sys.argv[1],sys.argv[2].split('=')[1]; WR=json.load(open(L+'/r2/words_x.json')); ED={'bra':'imslp317803','lit':'imslp575951'}
TR=sorted({(w['pl'],w['p']) for w in WR}); mac=arm=='mac'
def upgrade(k):
    """A look saved before the glued dynamic was cut off its word, brought to today's form."""
    k.held=getattr(k,'held',[]); k.alone=[]; k.own_copies=None; im=k.ink()
    for w in k.sure:
        own=PW.without_the_dynamic(im,k.scale,w.read_as,w.words[0],w.box) if len(w.words)==1 else w.box
        w.shared=len(w.words)==1 and PW.fold(w.read_as)!=w.words[0] and own==w.box; w.box=own
    return k
def page(pl,p):
    c=f'{OUT}/{arm}.{pl}.p{p}.look.pkl'
    if os.path.exists(c): return pickle.load(open(c,'rb'))
    m=pickle.load(open(f'{L}/r2/mv/{pl}.p{p}.pkl','rb')); R=cv2.imread(f'{L}/r2/mv/{pl}.p{p}.R.png',0); st=[PW.Staff(s['i'],s['sys'],s['lines'],s['x0']) for s in m['staves']]
    if not st: return None
    t=time.time(); g=lambda k:pickle.load(open(f'{L}/r3/read/{k}.{pl}.p{p}.pkl','rb'))['r']
    b=np.where(R<128,0,255).astype(np.uint8); lk=PW.read_page(R,b,st,p,mac=mac,first=g('V' if mac else 'G'),whole=g('T')); pickle.dump(lk,open(c,'wb')); print(pl,p,'sure',len(lk.sure),'boxes',len(lk.boxes),round(time.time()-t,1),flush=True); return lk
def bars(pl,p,m):
    """(page staff index, bar cell) -> his words there"""
    key={}; s_=-1; last=None
    for s in sorted(m['staves'],key=lambda s:s['top']):
        if s['sys']!=last: s_+=1; n=0; last=s['sys']
        key[s_,n]=s['i']; n+=1
    out={}
    for b in json.load(open(f'data/hand-truth/bars/{ED[pl]}/{p}.json'))['bars']:
        q=b['place']; k=key.get((q['system'],q['staff'])); out.setdefault(k,[]).append((q['cell_box_page_px'],[x.split('@')[0] for x in (b.get('marks') or '').split()],b.get('bar',q.get('bar'))))
    return out
T=collections.Counter(); H=collections.Counter(); lost=[]; ext=[]; wb=[]
for pl in ('bra','lit'):
    P=sorted(int(re.search(r'p(\d+)\.pkl',f).group(1)) for f in glob.glob(f'{L}/r2/mv/{pl}.p*.pkl')); P=[p for p in P if pool=='all' or (pl,p) in TR]
    K={p:page(pl,p) for p in P}; K={p:k for p,k in K.items() if k}
    for k in K.values(): upgrade(k)
    if pool!='alone': cs=PW.copies(list(K.values())); pats=PW.patterns(cs); pr=PW.printed_forms(cs); print(pl,[(k,n) for k,_,n in pats],pr)
    for p in P:
        if (pl,p) not in TR: continue
        lk=K[p]
        if pool=='alone': cs=PW.copies([lk]); pats=PW.patterns(cs); pr=PW.printed_forms(cs)
        A=PW.written_words(lk); B,ref=PW.guessed_words(lk,pats,pr); W=[(w,'READ') for w in A]+[(w,'BLUE') for w in B]; sp=lk.staves[0].sp
        m=pickle.load(open(f'{L}/r2/mv/{pl}.p{p}.pkl','rb')); mine=[w for w in WR if (w['pl'],w['p'])==(pl,p)]; hit=set()
        for q in mine:
            b=q['box']; bb=[b[0]-.3*sp,b[1]-.3*sp,b[2]+.3*sp,b[3]+.3*sp]; got=[]
            for i,(w,l) in enumerate(W):
                if PW.overlap(w.box,bb)>.4: hit.add(i); got+=[(PW._same(k),l) for k in w.words]
            need=[PW._same(k) for k in q['toks'] if len(k)>1 or k=='1']; ok=all(n in [g for g,_ in got] for n in need); T[pl,'right' if ok else 'wrong' if [g for g,_ in got if g not in need] else 'unread']+=1
            if ok: H[pl,'plain' if all((n,'READ') in got for n in need) else 'blue' if not any((n,'READ') in got for n in need) else 'mixed']+=1
            else: lost.append((pl,p,q['id'],' '.join(q['toks']),got))
        for i,(w,l) in enumerate(W):
            if i not in hit and set(w.words)-{'a','e'}: ext.append((pl,p,w.text,l,w.how,[int(v) for v in w.box]))
        # whose word, which bar: his marks of the bar the word is filed on
        tb=bars(pl,p,m); cells={}
        for si,mi,bx in m['cells']: cells.setdefault(si,[]).append((mi,bx))
        need=collections.Counter(); 
        for k,v in tb.items():
            for bx,ms,n in v:
                for x in ms:
                    c=BT.canon([x]); 
                    for z in c:
                        if BT.mark_kind(z)=='word': need[k,n,z]+=1
                        elif BT.mark_kind(z)=='dynamic' and '-' in z: need[k,n,z.split('-')[0]]+=1
        have=collections.Counter()
        for w,l in W:
            o=PW.owner_of(w,lk.staves)
            if o is None: wb.append((pl,p,w.text,l,'NO STAFF',[int(v) for v in w.box])); continue
            x=w.box[0]+.5*sp; n=next((n for bx,ms,n in tb.get(o[0],()) if bx[0]<=x<bx[2]),None); z=BT.canon([w.text])[0]
            cand=[kk for kk in need if kk[0]==o[0] and kk[1]==n and BT._hyphenless(kk[2])==BT._hyphenless(z)]
            if cand and have[cand[0]]<need[cand[0]]: have[cand[0]]+=1; H[pl,'bar right '+l]+=1
            else: H[pl,'bar wrong '+l]+=1; wb.append((pl,p,w.text,l,w.how,'staff',o[0],'bar',n,'his there',[kk[2] for kk in need if kk[0]==o[0] and kk[1]==n],[int(v) for v in w.box]))
        H[pl,'his marks']+=sum(need.values())
print(dict(T)); print(dict(H)); print('INVENTED',len(ext)); [print('  ',e) for e in ext]; print('NOT READ'); [print('  ',e) for e in lost]; print('STAFF/BAR DISAGREES'); [print('  ',e) for e in wb]
