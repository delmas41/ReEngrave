import json,sys
d=json.load(open('step0.json'))['bars']
L=[b for b in d if b.get('crop')]
look={1:'r8',2:'r8',3:'r8',4:'r8',5:'r8',6:'r8',7:'r4',8:'r8',9:'r8',10:'r8',11:'r8',14:'r8',19:'r8',20:'r8',25:'r8',32:'r8',33:'r8',34:'r8',43:'r8',
      15:'r4',16:'r4',18:'r4',21:'r4',22:'r4',41:'r4',42:'r4',24:'unsure'}
for i,b in enumerate(L,1):
    k=look.get(i,'not a rest')
    if k=='not a rest': continue
    print('%02d %s %s %s %s %s'%(i,'S' if b['seeded'] else '-',b['cell'],b['where'],b['name'],k))
    for c in b['clusters']: print('    CL w%.2f h%.2f st%.1f col%s prof%s cov%.2f %s rec=%s'%(c['w'],c['h'],c['step'],c['max_col'],c['profile'],c['coverage'],c['covered_by'],c['record']))
    for x in b['boxes']:
        if x['class'] not in ('staff',): print('    BOX',x['class'],round(x['score'],2),x['fate'])
    for p in b['pieces'][:4]: print('    PC w%.2f h%.2f st%.1f in%.2f alone=%s'%(p['w'],p['h'],p['step'],p['in_place'],p['alone_in_the_readers_window']))
