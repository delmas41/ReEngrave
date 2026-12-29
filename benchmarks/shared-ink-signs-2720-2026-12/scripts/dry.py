import pickle,geo,glob,os
GOOD=('the shape is here','the shape is here with other ink joined to it')
REF={'lit.p3':['3/0/5/12/9','3/0/6/12/9'],'bra.p1':['1/0/0/1/26','1/0/2/6/17','1/0/5/0/17'],'bra.p14':['14/0/3/1/5','14/0/11/1/8','14/0/11/1/10','14/1/2/1/1','14/1/2/1/10','14/1/2/3/9'],'bra.p19':['19/0/4/4/9','19/0/9/0/15','19/0/13/4/9','19/1/1/6/16','19/1/2/4/15','19/1/8/1/12','19/1/8/1/13','19/1/8/3/17'],'bra.p25':['25/0/3/4/26','25/0/4/3/6'],'bra.p10':['10/0/6/2/6','10/1/13/0/20']}
ov=lambda a,b:max(0,min(a[2],b[2])-max(a[0],b[0]))*max(0,min(a[3],b[3])-max(a[1],b[1]))/max(1,(a[2]-a[0])*(a[3]-a[1]))
def res(M,k):   # follow a "same ink as another box of my own kind" to the box that holds the reading
    m=M[k]
    if m['verdict']=='the same ink as another box':
        o=m['m'].get('same_as')
        if o in M and M[o]['kind']==m['kind']: return M[o]
    return m
import sys
if __name__=='__main__':
    tot=0
    for x in geo.X+['bra.p10']:
        f=geo.L+f'shape.{x}.pkl'
        if not os.path.exists(f): print('no shapes yet',x); continue
        P=pickle.load(open(f,'rb')); M=P['marks']; sp=P['sp']
        # A: refused heads
        for s in REF.get(x,[]):
            k='glyph/'+s; m=M.get(k)
            if m is None: print(x,s,'not on 12-27 boxes'); continue
            r=res(M,k); near=[(q[6:],n['cls'][10:],n['verdict'][:34],round(ov(m['box'],n['box']),2)) for q,n in M.items() if 'ccidental' in n['cls'] and ov(m['box'],n['box'])>.05]
            print('REFUSED',x,s,'| head:',r['verdict'],'cover',round(r['m']['cover'] or 0,2),'own',round(1-(r['m']['shared_px'] or 0)/max(1,r['m']['ink_px'] or 1),2),'shares',r['m']['shares_with'],r['m']['reason'][:60],'cand',m['m'].get('candidate'),'|',near)
        # B: every head box lying on a sign box (>= half): does the layer read a head there?
        n=c=0; L=[]
        for k,m in M.items():
            if 'notehead' not in m['cls']: continue
            on=[q for q,a in M.items() if 'ccidental' in a['cls'] and ov(m['box'],a['box'])>.5]
            if on:
                n+=1; r=res(M,k)
                if r['verdict'] in GOOD: c+=1; L.append((k[6:],'own',round(1-r['m']['shared_px']/max(1,r['m']['ink_px']),2),m['cls'][8:],[(q[6:],M[q]['cls'][10:],M[q]['verdict'][:30]) for q in on][:2]))
        print('ON-SIGN',x,'head boxes at least half on a sign box',n,'read as a whole head',c); [print('     ',l) for l in L]
