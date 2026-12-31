exec(open('crop.py').read())
import json,re
sel=[r for r in L if r['first_loss'] and (r['loss']=='note: accidental only' or re.search(r'accidental|sharp|flat|natural|sign',json.dumps([r['reason'],r['how'],r['reader'],r['evidence']]),re.I))]
sel.sort(key=lambda r:(pl(r),r['page'],r['where'],r['sub']))
out=[]
for i,r in enumerate(sel):
    o,v=data(r); ev=r['evidence']
    pre=ev.get('box') or ev.get('twin') or ev.get('his_box')
    if not pre or bbox(o,pre) is None:
        print(i,'NOBOX',pl(r),r['page'],r['where'],r['sub'],ev); out.append((i,r,None,None));continue
    box,cls=bbox(o,pre)
    sp=28 if pl(r)=='bra' else 30.8
    cellkey='/'.join(pre.split('/')[:5])+'/'
    signs=[]
    for s,l in o.items():
        if s.startswith(cellkey):
            b=bbox(o,s)
            if b and re.search(r'accidental|key',b[1]): signs.append((s,b))
    ex=[b[1][0] for b in signs]
    im=draw(r,box,'',sp,ex)
    im.save('case_%02d.png'%i)
    print('##',i,pl(r),r['page'],r['where'],r['sub'],r['loss'],'| note',pre.split('/',1)[1],cls,[round(a) for a in box])
    for s,(b,c) in signs:
        dx=((b[0]+b[2])/2-(box[0]+box[2])/2)/sp; dy=((b[1]+b[3])/2-(box[1]+box[3])/2)/sp
        if abs(dx)<4 and abs(dy)<2.5:
            q=[(x['quantity'],str(x.get('value'))[:40],x.get('reason')) for x in v.get(s,[])]
            qo=[(x['quantity'],str(x.get('value'))[:60]) for x in o.get(s,[]) if x['quantity'] in('sign_own_ink','sign_before_note_ink','accidental_staff_position')]
            print('    ',s.split('/')[-1],c,'dx %.1f dy %.1f'%(dx,dy),q,qo)
    nv=[(x['quantity'],str(x.get('value'))[:40],x.get('reason')) for x in v.get(pre,[]) if re.search('accid|sign|spell|pitch',x['quantity'])]
    print('    note:',nv)
    out.append((i,r,pre,box))
pickle.dump([(i,r,p,b) for i,r,p,b in out],open('sel.pkl','wb'))
