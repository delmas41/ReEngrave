"""Why a misspelled word was not saved: the reader's own patterns for this read; NAME. For each unread text row on the record: near words, copies here, best fit"""
import sys,pickle,collections,glob
from tools.omr.staged import page_words as PW
P='/Users/seanjohnson/Desktop/ReEngrave/library/_manager-reads-1231/probeEL/'
allp=len(sys.argv)>2 and sys.argv[2]=='book'
n=sys.argv[1]; looks=pickle.load(open(P+n+'.looks.pkl','rb'))
src=looks
if allp:
    src=[]
    for f in sorted(glob.glob(P+('bra' if n.startswith('bra') else 'lit')+'*.looks.pkl')): src+=pickle.load(open(f,'rb'))
cs=PW.copies(src); pats=PW.patterns(cs)
c=collections.Counter(k for k,_,_ in cs); print('copies',dict(c)); print('patterns',[(k,m) for k,_,m in pats])
for lk in looks:
    got,ref=PW.guessed_words(lk,pats,PW.printed_forms(cs))
    print('p',lk.page,'guessed',[(w.text,[round(v) for v in w.box],round(w.fit,2),w.how,w.read_as) for w in got]); 
    for r in ref: print('    refused',r['k'],[round(v) for v in r['b']],round(r['fit'],2),r['why'],r.get('spelled'))
    hits=PW.fits(lk.ink(),lk.scale,pats) if pats else []
    for q in lk.boxes:
        if PW.exact(q['t']) or not PW.looks_like_a_word(q,lk.staves) or any(PW.overlap(q['b'],w.box)>.4 for w in list(lk.sure)+got): continue
        hs=[(h['k'],round(h['v'],2)) for h in hits if PW.overlap(h['b'],q['b'])>.5]
        print('    unread',repr(q['t']),[round(v) for v in q['b']],'near',PW.near_words(q['t']),'fits here',hs)
