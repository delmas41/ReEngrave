"""PageLooks of the new words reader, rebuilt offline from the page render alone (Apple + Tesseract, no gather). NAME"""
import sys,os,pickle,time
for k in [k for k in os.environ if k.startswith('OMR_')]: del os.environ[k]
os.environ['OMR_WORDS_READ_OFF_THE_UNTOUCHED_PAGE']='1'
from tools.omr.staged import page_words as PW, dynamic_page_read as DPR, cell_map as CM
P='/Users/seanjohnson/Desktop/ReEngrave/library/_manager-reads-1231/probeEL/'; ED='/Users/seanjohnson/Desktop/ReEngrave/library/editions'
print('readers',PW.readers_available())
for n in sys.argv[1:]:
    PDF=ED+('/brahms/symphony-1-op68/brahms--symphony-1-op68--breitkopf-hartel-brahms--imslp317803.pdf' if n.startswith('bra') else '/beethoven/symphony-5-op67/beethoven--symphony-5-op67--henry-litolff-s-verlag-1870--imslp575951.pdf')
    pages={'bra01':[0,1],'bra35':[3,4,5],'bra78':[7,8],'bra1314':[13,14],'bra1819':[18,19],'bra2425':[24,25],'lit03':[0,1,2,3],'lit45':[4,5],'lit69':[6,7,8,9]}[n]
    out=[]
    for p in pages:
        if not n.startswith('bra') and p==0: continue
        (pws,cells),=CM.load_prepared(PDF,[p],**({} if n.startswith('bra') else dict(root=__import__('pathlib').Path('/Users/seanjohnson/Desktop/ReEngrave/library/_manager-reads-1231/probeEL/cellmaps/'+('probeEF/cellmaps' if p in (1,2,3,5,9) else 'probeEH/cm2' if p in (4,6) else 'probeEH/cm')))))
        lk=PW.read_page(DPR.gray_of(pws),pws.page.binary,PW.staves_of(pws),p)
        out.append(lk); print(n,p,[w.text for w in lk.sure],flush=True)
    pickle.dump(out,open(P+n+'.looks.pkl','wb'))
