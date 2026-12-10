import sys,json,collections
sys.path.insert(0,'.'); sys.path.insert(0,'benchmarks/detector-unboxed-heads-2026-11')
import pagecache as pc, cachelook as cl
pws,cells,local=pc.page('brahms',0)
names=cl.class_names()
out=[];lowest=collections.Counter()
for ci,c in enumerate(cells):
    isz,have=cl.lookup(c,confs=(0.25,0.03,0.01,0.02,0.04,0.05,0.1))
    lo=min(have); lowest[lo]+=1
    for conf in sorted(set((0.25,lo))):
        meta,arrays,_=have[conf]
        for (k,s,x0,y0,x1,y1) in cl.serve(c,meta,arrays,conf=conf,iou=0.7):
            px0,py0=cl.to_page(c,x0,y0);px1,py1=cl.to_page(c,x1,y1)
            out.append(dict(cell=ci,floor=conf,cls=names[k],score=s,rect=[px0,py0,px1,py1],sys=local.get(c.staff_index),m=c.measure_index))
json.dump(out,open(sys.argv[1],'w'))
print(len(out),lowest)
