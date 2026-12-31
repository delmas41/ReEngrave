import pickle
from tools.omr.staged import page_words as PW
P='/Users/seanjohnson/Desktop/ReEngrave/library/_manager-reads-1231/probeEL/'
a=pickle.load(open(P+'bra78.looks.pkl','rb'))
for before in ([a[0]],[]):
    a=pickle.load(open(P+'bra78.looks.pkl','rb')); before=[a[0]] if before else []
    print(len(before),[(w.text,[round(v) for v in w.box],round(w.fit,2),w.how) for w in PW.words_there(a[1],before)])
