import json,sys
rp=json.load(open(sys.argv[1]))
owners=rp['owners']; blocked=set(rp['blocked']); held=set(rp['held'])
for spec in sys.argv[2:]:
    name,x0,y0,x1,y1=spec.split(':'); x0,y0,x1,y1=map(float,(x0,y0,x1,y1))
    cy=(y0+y1)/2; sp=15.75
    wx0,wx1,wy0,wy1=x0-2.6*sp,x0+0.2*sp,cy-2.2*sp,cy+2.2*sp
    print('==',name)
    for s in rp['strokes']:
        b=s["box"]; b=[b[0],b[1],b[0]+b[2],b[1]+b[3]]; bx=(b[0]+b[2])/2; by=(b[1]+b[3])/2
        if wx0<=bx<=wx1 and wy0<=by<=wy1 and s['kind']!='horizontal':
            i=s['i']
            print('  s%d %s box %s len %.2f %s%s owner=%s trace=%s'%(i,s['kind'],[round(v) for v in b],s['len'],'BLOCKED(real head) ' if i in blocked else '','HELD ' if i in held else '',owners.get(str(i)),rp['trace'].get(str(i))))
    for f in rp['found']:
        b=f['box']
        if b[2]>=wx0 and b[0]<=wx1 and b[3]>=wy0 and b[1]<=wy1: print('  FOUND',f['type'],f.get('how'),b,f.get('head'))
