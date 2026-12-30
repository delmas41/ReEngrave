STEMSD={'C':0,'D':1,'E':2,'F':3,'G':4,'A':5,'B':6}
def dia(p):
    m=re.match(r'([A-G])[#bx]*(-?\d)',p); return int(m.group(2))*7+STEMSD[m.group(1)]
def locate(x,hs,bx,canvas):
    r=x['row']; sp=float(canvas.sp) if canvas.sp else 30.0
    mateb=[]; est=[]
    for truth,v,got in x['mates']:
        if truth==r['his'] : continue
        if v in('right','wrong') and got:
            c=[h for h in hs if h.get('pitch')==got and h['kind']=='note']
            for h in c[:4]:
                est.append((h['cx'],h['cy']-(dia(r['his'])-dia(truth))*sp/2,h['box'],v))
    if est:
        good=[e for e in est if e[3]=='right'] or est
        # nearest to any box of the cell at the right height
        def sc(e): 
            d=[abs((b['detail']['bbox_page_px'][1]+b['detail']['bbox_page_px'][3])/2-e[1]) for b in bx if abs((b['detail']['bbox_page_px'][0]+b['detail']['bbox_page_px'][2])/2-e[0])<2.2*sp]
            return min(d or [99])
        e=min(good,key=sc); return e[0],e[1],sp,[e2[2] for e2 in est]
    ev=r.get('evidence') or {}
    for k in('his_box','box'):
        if ev.get(k):
            for b in bx:
                if b['subject']==ev[k]:
                    bb=b['detail']['bbox_page_px']; return (bb[0]+bb[2])/2,(bb[1]+bb[3])/2,sp,[bb]
    if ev.get('twin'):
        for b in bx:
            if b['subject']==ev['twin']:
                bb=b['detail']['bbox_page_px']; return (bb[0]+bb[2])/2,(bb[1]+bb[3])/2,sp,[bb]
    return None

def np_(p):
    m=re.match(r'^([A-G])(-?\d?)(\d)$',p)
    if not m: return p
    a=m.group(2); alt={'':'','1':'#','-1':'b','2':'x','-2':'bb'}.get(a,'')
    return m.group(1)+alt+m.group(3)
