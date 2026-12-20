import sys; sys.path.insert(0,'/Users/seanjohnson/Desktop/ReEngrave/.claude/worktrees/agent-a2512009ec45bdfa4')
import pickle
from tools.omr.instruments import lookup
c=pickle.load(open('cands_ocr.pkl','rb'))
TRUTH={(137,0):['V.I.','V.II.','Viole','Celli','C.B.'],(140,2):['Ob.','Fag.','V.I.','V.II.','Viole','Cel.','C.B.'],(141,0):['Fl.I.','Fl.II.','Ob.','Cl.','Fag.'],(142,0):['Picc.'],
(142,1):[None]*6+['Cor.1.2.','Cor.3.4.','Tr.F','2.Tr.ten.','Tr.basso','Timp.Des As'],(143,0):['Pic.','Cl.','Cor.1.2.','Cor.3.4.','Tr.','2.Tr.ten.','Tr.basso','Timp.'],(143,1):['Pic.','Cl.'],(144,1):['Pic.']}
for x in c:
    t=TRUTH.get(x['sys']) if x['name']=='tch' else None
    x['truth']=t[x['staff']] if t and x['staff']<len(t) else None
    for k in ('tess','surya'):
        m=lookup(x[k]) if x[k] else None
        x[k+'_inst']=m.instrument.name if m else None
for x in c:
    if x['truth'] or x['tess_inst'] or x['surya_inst']:
        print(x['name'],x['sys'],x['staff'],'dx',x['dx'],x['dx1'],'dy',x['dy'],'dyp',x['dyp'],'h',x['h'],'| T',repr(x['tess']),x['tess_inst'],'| S',repr(x['surya']),x['surya_inst'],'| truth',x['truth'])
print('--- truth with no candidate')
have={(x['sys'],x['staff']) for x in c if x['truth']}
for s,t in TRUTH.items():
    for i,n in enumerate(t):
        if n and (s,i) not in have: print('MISSED',s,i,n)
pickle.dump(c,open('cands_e.pkl','wb'))
