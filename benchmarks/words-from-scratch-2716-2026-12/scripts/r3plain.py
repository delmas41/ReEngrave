"""ordinary words on the music pages: 4 letters or more, spelled the same by Apple and Tesseract at the same place, not on the term list"""
from r3count import *; from r3lib import *
for pl in('sai','dvo'):
    use('mac',[pl]); c=collections.Counter(); it=[]
    for p in EIGHT[pl]:
        for w in d.A[pl,p]:
            f=fold(w['t'])
            if len(f)<4 or exact(w): continue
            if any(fold(q['t'])==f and ov(q['b'],w['b'])>.4 for q in d.T_[pl,p]): c[w['t']]+=1; it.append((pl,p,w['t'],w['b']))
    print(pl,len(it),c.most_common()); sheet(it,out=f'{L}/r3/plain.{pl}.png')
