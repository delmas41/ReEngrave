import sys,pickle,numpy as np,statistics as stt
sys.path.insert(0,'.')
import finder as F
T=pickle.load(open('table.pkl','rb'))
def staff_of(page,sys_i,cy):
    st,_=F.cmap('lit',page)
    c=[s for s in st if s['system_index']==sys_i]
    return min(c,key=lambda s:abs((s['line_ys'][0]+s['line_ys'][4])/2-cy))
res=[]
for o in T:
    r=o['r']
    if len(o['heads'])!=2: continue
    lo,up=o['heads']; tl,tu=o['truepos']
    if tu<-2 or tl>10 or tu>9 or tl<-1: continue
    if tl-tu<2: continue
    page=int(r['page'])
    d=up['det']; detp=d.get('detector_position_float',up['pos']); dl=lo['det'].get('detector_position_float',lo['pos'])
    ub,lb=up['box'],lo['box']; uc=(ub[1]+ub[3])/2; lc=(lb[1]+lb[3])/2
    # grid from record: half step from position difference? use page px per step from cell map
    s=staff_of(page,int(r['system']),up['cy']); ys=s['line_ys']; hs=(ys[4]-ys[0])/8
    # local top via record: top = uc - detp*hs
    top=uc-detp*hs
    Hl=lb[3]-lb[1]; Hu=ub[3]-ub[1]
    e2=(ub[1]+Hl/2-top)/hs
    gap=(lb[1]-ub[3])/hs   # + = white between boxes, - = overlap
    ok=round(up['pos'])==tu
    res.append((ok,r['page'],r['instrument'][:5],r['bar'],r['printed'],round(detp-tu,2),round(e2-tu,2),round(dl-tl,2),round(Hu/hs/2,2),round(Hl/hs/2,2),round(gap,2),round((lc-uc)/hs,2)))
print('ok p inst bar printed | upbox-true | top+Hlow/2-true | lowbox-true | Hup_sp Hlow_sp | gap_steps | centre_sep_steps')
for x in sorted(res,key=lambda x:x[5]): print(*x,sep='\t')
import numpy as np
a=np.array([x[5] for x in res]); b=np.array([x[6] for x in res]); c=np.array([x[7] for x in res])
print('upbox mean %.2f sd %.2f ; top+H/2 mean %.2f sd %.2f ; lowbox mean %.2f sd %.2f'%(a.mean(),a.std(),b.mean(),b.std(),c.mean(),c.std()))
print('wrong under E1',sum(abs(a)>=.5),'under E2',sum(abs(b)>=.5), 'n',len(a))
print('--- E4: upper box extended down to the lower box top (only where a gap)')
res4=[]
for o in T:
    r=o['r']
    if len(o['heads'])!=2: continue
    lo,up=o['heads']; tl,tu=o['truepos']
    if tu<-2 or tl>10 or tu>9 or tl<-1 or tl-tu<2: continue
    page=int(r['page']); d=up['det']; detp=d.get('detector_position_float',up['pos'])
    ub,lb=up['box'],lo['box']; uc=(ub[1]+ub[3])/2
    s=staff_of(page,int(r['system']),up['cy']); ys=s['line_ys']; hs=(ys[4]-ys[0])/8
    top=uc-detp*hs
    nb=max(ub[3],lb[1]); e4=((ub[1]+nb)/2-top)/hs
    ok0=round(up['pos'])==tu; ok4=round(e4)==tu
    res4.append((ok0,ok4,r['page'],r['instrument'][:5],r['bar'],r['printed'],round(detp-tu,2),round(e4-tu,2),round(up['pos']-tu,2)))
for x in sorted(res4,key=lambda x:x[7]): print(*x,sep='\t')
print('fixed',sum(1 for x in res4 if not x[0] and x[1]),'broken',sum(1 for x in res4 if x[0] and not x[1]))
