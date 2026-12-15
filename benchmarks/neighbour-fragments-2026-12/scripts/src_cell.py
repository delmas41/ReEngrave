import json,pickle,sys,numpy as np
from PIL import Image,ImageDraw,ImageFont
by=pickle.load(open('by.pkl','rb'))
rgb=Image.fromarray(np.load('rgb1.npy'))
def cellglyphs(st,ce):
    pre='glyph/1/0/%d/%d/'%(st,ce)
    return {k:v for k,v in by.items() if k.startswith(pre) and int(k.split('/')[-1])<100000}
def staffinfo(st):
    d={}
    for r in by.get('staff/1/0/%d'%st,[]):
        if r['quantity'] in('staff_lines','staff_spacing','staff_extent'): d[r['quantity']]=r['value']
    return d
def summ(k,rs,verbose=True):
    box=None;cls=None;cat=None;out=[]
    for r in rs:
        q=r['quantity']
        if q=='glyph_box': box=r['detail']['bbox_page_px'];cls=r['value'][0];cat=r['detail'].get('category');conf=r['score']
    n=k.split('/')[-1]
    line='%3s %-22s %-10s conf=%.2f box=%s'%(n,cls,cat,conf if box else 0,[round(x) for x in box] if box else None)
    ex=[]
    for r in rs:
        q=r['quantity']
        if r['_t']=='v': ex.append('V:%s=%s(%s)'%(q,r['value'] if not isinstance(r['value'],(dict,list)) else str(r['value'])[:40],r.get('reason')))
        elif r['_t']=='a' and q not in('notehead_recentre','page_mark_owner','head_ink','page_span','system_arc','ledger_owner_density'): ex.append('A:%s(%s)'%(q,r.get('reason')))
        elif q in('notehead_staff_position','notehead_class','rest'): ex.append('O:%s=%s'%(q,str(r['value'])[:40]))
    return line+'\n      '+' '.join(ex)
if __name__=='__main__':
    st,ce=int(sys.argv[1]),int(sys.argv[2])
    g=cellglyphs(st,ce)
    for k in sorted(g,key=lambda k:int(k.split('/')[-1])):
        cat=[r for r in g[k] if r['quantity']=='glyph_box']
        if cat and cat[0]['detail'].get('category') in ('notehead','rest','flag','beam','stem','accidental','dot','augmentation_dot') or len(sys.argv)>3:
            print(summ(k,g[k]))
