import sys,pickle,numpy as np
from tools.omr.staged import letter_molds as LM
P='/Users/seanjohnson/Desktop/ReEngrave/library/_manager-reads-1231/probeEL/'
K=('staff_line','barline','bracket','clef','key','meter','word','dynamic','arc','hairpin','tremolo','accidental','rest','notehead','stem','beam','flag','ledger_line','dot','mark','other')
n=sys.argv[1]; st=pickle.load(open(P+n+'.molds.pkl','rb')); out=pickle.load(open(P+n+'.fills.pkl','rb'))
for look in st.pages:
    c=np.load(P+'canvas.%s.p%d.npz'%(n,look.page)); c={k:c[k] for k in c.files}
    ink=look.unpack('ink'); held=look.unpack('held'); H=min(ink.shape[0],c['ink'].shape[0]); 
    fam=np.where(c['incell'],c['fam'],c['afam'])|c['pfam']
    print('ink agree', float((ink[:H]==c['ink'][:H]).mean()))
    for i,k in enumerate(K[:2]): pass
    bar=(fam>>1&1).astype(bool)&ink
    print('p',look.page,'barline ink px by claim_readout',int(bar.sum()),'of it held in _lm_held',round(float((bar&held).sum()/bar.sum()),3))
    for f in out[look.page][0]:
        x0,y0,x1,y1=[int(round(v)) for v in f['box']]; sl=(slice(y0,y1),slice(x0,x1))
        fr=ink[sl]&~held[sl]; b=bar[sl]; o=(fam[sl]!=0)|c['staff'][sl]
        s=look.staves[(f['system'],f['staff'])]
        print(f['key'],f['system'],f['staff'],f.get('cell'),'free px',int(fr.sum()),'of free: barline %.2f, staff line %.2f, any owner %.2f'%((fr&b).sum()/fr.sum(),(fr&c['staff'][sl]).sum()/fr.sum(),(fr&o).sum()/fr.sum()),'y vs staff', 'above' if y1<s[0] else 'below' if y0>s[-1] else 'on')
