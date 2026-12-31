import json,collections,os,sys
from concurrent.futures import ProcessPoolExecutor
from tools.omr.staged import bar_truth as B
B.EDITION_OF['litolff-fullsize']='imslp575951'; B.PLATE_OF_EDITION['imslp575951']='litolff-fullsize'
P='/private/tmp/claude-501/s/856574397030/scratchpad'
S=P+'/l2743'
L='litolff-fullsize'; Br='brahms'
def arms():
    A=[]  # (lane, label, off, on, plate, pages)
    r=P+'/l2737/rout'
    for n,pl,pg in [('bra01',Br,[1]),('bra1419',Br,[14,19]),('lit139',L,[1,3,9])]:
        A.append(('2.737','',f'{r}/unset/{n}.musicxml',f'{r}/on/{n}.musicxml',pl,pg))
    for n,pl,pg in [('bra11925',Br,[1,19]),('bra14',Br,[14]),('lit12',L,[1]),('lit3',L,[3]),('lit789',L,[9])]:
        A.append(('2.726+2.728+2.734','',f'{P}/l2726/arm/o_unset/{n}.musicxml',f'{P}/l2726/arm/o_eight/{n}.musicxml',pl,pg))
        A.append(('2.544','',f'{P}/l2544/unset.r2/{n}.musicxml',f'{P}/l2544/both.r2/{n}.musicxml',pl,pg))
        A.append(('2.730 same-side','',f'{P}/l2730/m4/{n}.unset.musicxml',f'{P}/l2730/m4/{n}.on.musicxml',pl,pg))
    A.append(('2.730 wedge','',f'{P}/l2730/bra11925.unset.musicxml',f'{P}/l2730/bra11925.w.musicxml',Br,[1,19]))
    for n,pl,pg in [('bra14',Br,[14]),('lit12',L,[1]),('lit3',L,[3]),('lit789',L,[9])]:
        A.append(('2.727','',f'{P}/l2727/out/off/{n}.musicxml',f'{P}/l2727/out/on/{n}.musicxml',pl,pg))
    A.append(('2.722 words (real read)','',P+'/l2722/out/bra14.base.musicxml',P+'/l2722/out/bra14.on.musicxml',Br,[14]))
    A.append(('2.722 words (real read)','',P+'/l2722/out/lit789.base.musicxml',P+'/l2722/out/lit789.on.musicxml',L,[9]))
    A.append(('2.722 words (replay)','',P+'/l2722/rp/lit.p1.off.musicxml',P+'/l2722/rp/lit.p1.on.musicxml',L,[1]))
    A.append(('2.724a','',P+'/l2724/arms/F.lit035.unset.musicxml',P+'/l2724/arms/F.lit035.onW.musicxml',L,[3]))
    for n,pl,pg in [('bra01',Br,[1])]:
        A.append(('2.726+2.728+2.734 (read today)','',f'{P}/l2726/reads/bra01.unset.musicxml',f'{P}/l2726/reads/bra01.on.musicxml',pl,pg))
    A.append(('CONTROL l2737 unset vs itself','',f'{r}/unset/bra01.musicxml',f'{r}/unset/bra01.musicxml',Br,[1]))
    return A
def score(f,pl,pg):
    out={}
    for it in B.score_file(open(f).read(),pl,pg)['items']:
        k=(pl,it['kind'],it['page'],it['system'],it['staff'],it['cell'],str(it.get('sub')))
        out[k]=it['verdict']
    return out
def one(a):
    lane,_,off,on,pl,pg=a
    if not (os.path.exists(off) and os.path.exists(on)): return (lane,pl,pg,None,off,on)
    x=score(off,pl,pg); y=score(on,pl,pg)
    g=[];bad=[]
    for k,v in x.items():
        w=y.get(k)
        if v!='right' and (w=='right' or (w is None and (k[1]=='extra' or k[6].startswith('extra')))): g.append(k)
        if v=='right' and w!='right': bad.append(k)
    return (lane,pl,pg,g,bad,off)
if __name__=='__main__':
    with ProcessPoolExecutor(4) as ex: R=list(ex.map(one,arms()))
    json.dump(R,open(S+'/gain.json','w'))
    for lane,pl,pg,g,bad,off in R:
        print(lane,pl,pg,'MISSING FILE' if g is None else 'gained %d, right lost %d'%(len(g),len(bad)), '' if g is None else dict(collections.Counter((k[2],k[1]) for k in g)))
