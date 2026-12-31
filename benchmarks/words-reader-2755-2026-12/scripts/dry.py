"""Dry run of the claim rule. A: 2.710's own page_fills, held as it is / + ink claim_readout gives a barline or staff line / + every mark but words. B: each word of the new reader: whose ink is under it."""
import sys,os,pickle,numpy as np
for k in [k for k in os.environ if k.startswith('OMR_')]: del os.environ[k]
os.environ['OMR_WORDS_READ_OFF_THE_UNTOUCHED_PAGE']='1'
from tools.omr.staged import letter_molds as LM
P='/Users/seanjohnson/Desktop/ReEngrave/library/_manager-reads-1231/probeEL/'
K=('staff_line','barline','bracket','clef','key','meter','word','dynamic','arc','hairpin','tremolo','accidental','rest','notehead','stem','beam','flag','ledger_line','dot','mark','other')
B={k:1<<i for i,k in enumerate(K)}
for n in sys.argv[1:]:
    st=pickle.load(open(P+n+'.molds.pkl','rb')); molds=LM.build_molds(st.copies); shapes=LM.build_shapes(st.copies)
    rec=pickle.load(open(P+n+'.slim.pkl','rb'))
    for look in st.pages:
        try: c=np.load(P+'canvas.%s.p%d.npz'%(n.split('.')[0],look.page))
        except FileNotFoundError: continue
        c={k:c[k] for k in c.files}
        ink=look.unpack('ink'); held=look.unpack('held'); read=look.unpack('read')
        fam=np.where(c['incell'],c['fam'],c['afam'])|c['pfam']
        h=min(ink.shape[0],fam.shape[0]); w=min(ink.shape[1],fam.shape[1])
        def pad(m):
            o=np.zeros(ink.shape,bool); o[:h,:w]=m[:h,:w]; return o&ink
        line=pad(((fam&(B['barline']|B['staff_line']))>0)|c['staff'])
        notes=sum(B[k] for k in('notehead','stem','beam','flag','ledger_line','dot','mark','accidental','rest'))
        marks=pad((fam&notes)>0); head=pad((fam&(B['clef']|B['key']|B['meter']|B['bracket']))>0)
        def run(hd):
            f=LM.page_fills(ink,hd,read,look.staves,look.cells,molds,shapes=shapes); LM.apply_bar_nevers(f,look.words_in_bar,look.dynamics_in_bar)
            return {(x['key'],round(x['box'][0]/12),round(x['box'][1]/12)):x for x in f if 'stop' not in x}
        a=run(held); b=run(held|line); d=run(held|line|marks|head)
        show=lambda r:{t:sum(1 for k in r if k[0]==t) for t in sorted({k[0] for k in r})}
        print('A',n,look.page,'as filed',show(a),'| + barline and staff-line ink',show(b),'| + every note mark, clef, key, meter',show(d))
        near=lambda k,r:any(k[0]==q[0] and abs(k[1]-q[1])<3 and abs(k[2]-q[2])<3 for q in r)
        for k,x in a.items():
            if k[0]!='word:1' or near(k,b): print('    ',k[0],[round(v) for v in x['box']],'R %.2f'%x['R'],'kept by line rule' if near(k,b) else 'stopped by line rule','| kept by all' if near(k,d) else '| stopped by all')
        for k,x in {**b,**d}.items():
            if not near(k,a): print('     NEW',k[0],[round(v) for v in x['box']])
        # B
        wf=pad((fam&(B['word']|B['dynamic']))>0)
        rows=[]
        for r in rec['observations']:
            if r['subject'].split('/')[1]!=str(look.page): continue
            dd=r['detail']
            if r['quantity']=='direction_word' or (r['quantity']=='letter_mold_fill' and r['reader']=='page_words'):
                for bx in (dd.get('ink_boxes') or [dd['bbox_page_px']])[:1] if False else [dd['bbox_page_px']]:
                    x0,y0,x1,y1=[int(round(v)) for v in bx]; sl=(slice(y0,y1),slice(x0,x1)); t=ink[sl].sum()
                    free=~wf[sl]
                    rows.append((round(float((line[sl]&free).sum()/max(1,t)),2),round(float((marks[sl]&free).sum()/max(1,t)),2),r['value'],r['quantity'][:6],[x0,y0,x1,y1]))
        L=[q[0] for q in rows]; M=[q[1] for q in rows]
        print('B',n,look.page,'words',len(rows),'line-owned share: max %.2f, over .5: %d'%(max(L or [0]),sum(v>.5 for v in L)),'| note-mark share: max %.2f, over .5: %d'%(max(M or [0]),sum(v>.5 for v in M)))
        for q in sorted(rows,key=lambda q:-(q[0]+q[1]))[:4]: print('      ',q)
