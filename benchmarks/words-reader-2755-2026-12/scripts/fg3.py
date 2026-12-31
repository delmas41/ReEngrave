import os,pickle
os.environ['OMR_WORDS_READ_OFF_THE_UNTOUCHED_PAGE']='1'
from tools.omr.staged import page_words as PW, gather as G, cell_map as CM, record as R
P='/Users/seanjohnson/Desktop/ReEngrave/library/_manager-reads-1231/probeEL/'
PDF='/Users/seanjohnson/Desktop/ReEngrave/library/editions/brahms/symphony-1-op68/brahms--symphony-1-op68--breitkopf-hartel-brahms--imslp317803.pdf'
looks={l.page:l for l in pickle.load(open(P+'bra78.looks.pkl','rb'))}
PW.read_page=lambda gray,binary,staves,page,scope=None,**k: looks[page]
orig=PW.words_there
def spy(lk,before=(),scope=None):
    r=orig(lk,before,scope); print('words_there page',lk.page,'before',[b.page for b in before],'own copies before',[len(b.own_copies or ()) for b in before],'->',[w.text for w in r]); return r
PW.words_there=spy
st=PW.State()
for p in (7,8):
    (pws,cells),=CM.load_prepared(PDF,[p])
    print(type(pws), getattr(pws,'page_words_before','unset'))
    pws.page_words_before=st.pages
    keys={s.staff_index:(s.system_index,0) for s in pws.staves}
    pd=G._direction_page_dict(pws,cells,{s.staff_index:(s.system_index,i) for i,s in enumerate(pws.staves)},{})
    c,f,info,lk=PW.for_gather(pws,pd,keys,None)
    print(p,'there filed',list(info['word_there'].items()))
    st.pages.append(lk)
