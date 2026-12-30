import pickle
from pop import *
L18=[('bra','Bassoon','276'),('bra','Bassoon','362'),('bra','Oboe','274'),('bra','Oboe','365'),('bra','Oboe','366'),('bra','Viola','263'),('bra','Viola','276'),('bra','Violin','362'),('bra','Violin','363'),
('lit','Bassoon','170'),('lit','Bassoon','221'),('lit','Clarinet','149'),('lit','Clarinet','155'),('lit','Clarinet','296'),('lit','Clarinet','302'),('lit','Violin','168'),('lit','Violin','170')]
def lost(C):
    out=[]
    for n in C:
        if n['printed'] and n['status']=='lost' and (n['pub'],n['ins'],str(n['bar'])) in L18: out.append(n)
    return out
