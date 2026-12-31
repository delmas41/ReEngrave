import pickle
from tools.omr.staged import page_words as PW
P='/Users/seanjohnson/Desktop/ReEngrave/library/_manager-reads-1231/probeEL/'
f=lambda ws:sorted((x.text,round(x.box[0]),round(x.box[1])) for x in ws)
for n,i in(('bra35',1),('bra35',2),('bra1314',1),('bra2425',1),('bra1819',1),('bra01',1)):
    rec=pickle.load(open(P+n+'.slim.pkl','rb')); 
    a=pickle.load(open(P+n+'.looks.pkl','rb')); pg=a[i].page
    r=sorted((x['detail']['word_there'],round(x['detail']['bbox_page_px'][0]),round(x['detail']['bbox_page_px'][1])) for x in rec['abstentions'] if x['quantity']=='direction_word' and x['subject'].split('/')[1]==str(pg) and x['detail'].get('word_there') and x['detail'].get('page_readings') in([''],)or 0)
    print(n,pg,'\n  record (shape only)',r,'\n  replay with earlier pages',f(PW.words_there(a[i],a[:i])))
    a=pickle.load(open(P+n+'.looks.pkl','rb')); print('  replay this page alone  ',f(PW.words_there(a[i],[])))
