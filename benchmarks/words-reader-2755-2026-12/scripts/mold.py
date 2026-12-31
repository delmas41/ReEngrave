"""usage: mold.py NAME PDFKEY : 2.710's own functions run again on the saved ON record; control = the record's own fills; then held + the ink claim_readout gives an owner"""
import sys,os,json,pickle,numpy as np,time
for k in [k for k in os.environ if k.startswith('OMR_')]: del os.environ[k]
os.environ['OMR_WORDS_READ_OFF_THE_UNTOUCHED_PAGE']='1'
from tools.omr.staged import gather as G, letter_molds as LM, cell_map as CM, claim_readout as C
from tools.omr.staged.review import rerun as RR
from tools.omr.staged.record import Q,READERS
from tools.omr.staged import record as R
P='/Users/seanjohnson/Desktop/ReEngrave/library/_manager-reads-1231/probeEL/'
ED='/Users/seanjohnson/Desktop/ReEngrave/library/editions'
n=sys.argv[1]; OFF=len(sys.argv)>2 and sys.argv[2]=='off'   # off: the switch-off records, the words reader unset
if OFF: del os.environ['OMR_WORDS_READ_OFF_THE_UNTOUCHED_PAGE']
PDF=ED+('/brahms/symphony-1-op68/brahms--symphony-1-op68--breitkopf-hartel-brahms--imslp317803.pdf' if n.startswith('bra') else '/beethoven/symphony-5-op67/beethoven--symphony-5-op67--henry-litolff-s-verlag-1870--imslp575951.pdf')
rec=json.load(open(P+'off-records/%s.rec.json'%n if OFF else '/Users/seanjohnson/Desktop/ReEngrave/library/_manager-reads-1230/allon/%s.on.rec.json'%n))['record']; rec['verdicts']=[]
filed=[r for r in rec['observations'] if r['quantity']=='letter_mold_fill']
old=lambda r: r['quantity']=='letter_mold_fill' or (r['quantity']=='dynamic_page_read' and r['reader']=='letter_molds')
for k in ('observations','abstentions'): rec[k]=[r for r in rec[k] if not old(r)]
log,_=RR.rebuild_gather(rec); del rec
pages=sorted({r.subject.page for r in log.rows(Q.CELL_BOX)}) if hasattr(log,'rows') and False else None
import re
pages={'bra01':[0,1],'bra35':[3,4,5],'bra78':[7,8],'bra1314':[13,14],'bra1819':[18,19],'bra2425':[24,25],'lit03':[0,1,2,3],'lit45':[4,5],'lit69':[6,7,8,9]}[n]
state=LM.LetterMoldState()
for p in pages:
    if not n.startswith('bra') and p==0: continue
    (pws,cells),=CM.load_prepared(PDF,[p],**({} if n.startswith('bra') else dict(root=__import__('pathlib').Path('/Users/seanjohnson/Desktop/ReEngrave/library/_manager-reads-1231/probeEL/cellmaps/'+('probeEF/cellmaps' if p in (1,2,3,5,9) else 'probeEH/cm2' if p in (4,6) else 'probeEH/cm')))))
    G.gather_letter_mold_page(log,p,G._lm_gray(pws),state,progress=True)
    look=state.pages[-1]; read=look.unpack('read')
    for r in filed:
        if r['reader']=='page_words' and r['subject'].split('/')[1]==str(p):
            x0,y0,x1,y1=(int(round(v)) for v in r['detail']['bbox_page_px']); read[max(0,y0-2):y1+2,max(0,x0-2):x1+2]=True
    look.read_bits=LM.pack(read&look.unpack('ink'))
pickle.dump(state,open(P+n+('.off' if OFF else '')+'.molds.pkl','wb'))
molds=LM.build_molds(state.copies); shapes=LM.build_shapes(state.copies)
print('molds',{k:len(state.copies[k]) for k in molds})
def fills(look,held):
    f=LM.page_fills(look.unpack('ink'),held,look.unpack('read'),look.staves,look.cells,molds,shapes=shapes)
    LM.apply_bar_nevers(f,look.words_in_bar,look.dynamics_in_bar); return f
out={}
for look in state.pages:
    base=[f for f in fills(look,look.unpack('held')) if 'stop' not in f]
    rec_=[r for r in filed if r['reader']=='letter_molds' and r['subject'].split('/')[1]==str(look.page) and r['detail'].get('kind')!='players']
    print('p',look.page,'replayed',len(base),'record',len(rec_)); out[look.page]=(base,rec_)
pickle.dump(out,open(P+n+('.off' if OFF else '')+'.fills.pkl','wb'))
