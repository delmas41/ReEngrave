"""Rule B/C: what each page knows as TEXT while it is read, (1) as wired today: this page alone, words of three letters or more; (2) with the earlier pages;
(3) with the earlier pages and `a 2`. Then what the fills after the last page would write: those plus the whole score's patterns. Offline, real page_words functions."""
import pickle,glob,re,ast
from tools.omr.staged import page_words as PW
P='/Users/seanjohnson/Desktop/ReEngrave/library/_manager-reads-1231/probeEL/'
ov=lambda b,ws:any(PW.overlap(b,w[1])>.4 for w in ws)
for book in ('bra','lit'):
    L=[]
    for f in sorted(glob.glob(P+book+'*.looks.pkl')): L+=pickle.load(open(f,'rb'))
    L.sort(key=lambda l:l.page); last=PW.copies(L); pats=PW.patterns(last); forms=PW.printed_forms(last)
    for i,lk in enumerate(L):
        def there(before):
            cs=[c for k in [*before,lk] for c in (k.own_copies or PW.copies([k]))]; p=PW.patterns(cs)
            if not p: return []
            PW.guessed_words(lk,p,PW.printed_forms(cs)); return [(w.words[0],[round(v) for v in w.box],round(w.fit,2)) for w in lk.alone]
        now=[w for w in there([]) if len(w[0])>=3]; pre=there(L[:i])
        PW.guessed_words(lk,pats,forms); end=[(w.words[0],[round(v) for v in w.box],round(w.fit,2)) for w in lk.alone]
        two=[w for w in pre if len(w[0])<3]; pre3=[w for w in pre if len(w[0])>=3]
        print(book,'p',lk.page,'known today',len(now),'| + earlier pages',[w for w in pre3 if not ov(w[1],now)],'| a 2 known',len(two),two,'| unsaid by earlier pages',[w for w in now if not ov(w[1],pre3)])
        print('      after the last page',len(end),'| kept only because known earlier',[w for w in pre if not ov(w[1],end)])
