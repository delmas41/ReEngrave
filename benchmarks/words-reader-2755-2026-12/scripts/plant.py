"""Control for rule 1 on the other publisher: Brahms' own "1." shape (a REAL printed one) laid on Litolff's judged pages, whose pages print no "1." to copy. Lost = a "1." written on a line."""
import os,pickle,numpy as np,sys
for k in [k for k in os.environ if k.startswith('OMR_')]: del os.environ[k]
from tools.omr.staged import letter_molds as LM
P='/Users/seanjohnson/Desktop/ReEngrave/library/_manager-reads-1231/probeEL/'
b=LM.build_molds(pickle.load(open(P+'bra01.molds.pkl','rb')).copies)['word:1']
for n in ('lit03','lit45','lit69'):
    st=pickle.load(open(P+n+'.molds.pkl','rb')); molds=dict(LM.build_molds(st.copies)); shapes=dict(LM.build_shapes(st.copies)); molds['word:1']=b; shapes['word:1']=b
    for look in st.pages:
        f=P+'canvas.%s.p%d.npz'%(n,look.page)
        if not os.path.exists(f): continue
        c=np.load(f); fam=np.where(c['incell'],c['fam'],c['afam'])|c['pfam']; line=((fam&3)>0)|c['staff']; ink=look.unpack('ink'); o=np.zeros(ink.shape,bool); h,w=min(ink.shape[0],line.shape[0]),min(ink.shape[1],line.shape[1]); o[:h,:w]=line[:h,:w]
        r=[]
        for hd in (look.unpack('held'),look.unpack('held')|(o&ink)):
            x=LM.page_fills(ink,hd,look.unpack('read'),look.staves,look.cells,molds,shapes=shapes); LM.apply_bar_nevers(x,look.words_in_bar,look.dynamics_in_bar); r.append([[round(v) for v in q['box']] for q in x if 'stop' not in q and q['key']=='word:1'])
        print(n,look.page,'planted "1." as today',len(r[0]),'with the lines held',len(r[1]),r[1][:6],flush=True)
