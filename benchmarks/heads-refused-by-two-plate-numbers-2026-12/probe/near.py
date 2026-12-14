import json,sys
rows=json.load(open(sys.argv[1])); key=json.load(open(sys.argv[2]))
kept=[r for r in rows if r['status'] in('kept','narrowed')]
for k in key:
    pg=k['subject'].split('/')[1]; x0,y0,x1,y1=k['bbox_page']; cx,cy=(x0+x1)/2,(y0+y1)/2; sp=next(r for r in rows if r['subject']==k['subject'])['staff_spacing']
    c=[(max(0,min(x1,a1)-max(x0,a0))*max(0,min(y1,b1)-max(y0,b0))/((x1-x0)*(y1-y0)), ((((a0+a1)/2-cx)**2+((b0+b1)/2-cy)**2)**.5)/sp, r['subject'],r['cls'][8:]) for r in kept if r['subject'].split('/')[1]==pg for a0,b0,a1,b1 in [r['bbox_page']]]
    b=max(c) if c else None; d=min(c,key=lambda t:t[1]) if c else None
    print(k['n'],k['subject'],k['cls'][8:],"w%.2f h%.2f"%(k['w_page_sp'],k['h_page_sp']),"maxoverlap %.2f"%b[0] if b else '-',"nearest %.2fsp %s %s"%(d[1],d[2],d[3]) if d else '-')
