"""EK control: heads INSIDE the staff he has answered (every one, not a sample), placed by the middle of their round ink against their own bar's lines. Must be able to fail: staff lines cut and join heads here."""
import sys; sys.path.insert(0,'/private/tmp/claude-501/s/856574397030/scratchpad/probeEK')
from var2 import *
c=collections.Counter(); bad=[]
for n in (sys.argv[1].split(',') if len(sys.argv)>1 else SETS):
    pub,pgs=SETS[n]; D=load(n)
    for pg in pgs:
        gray=page(pub,pg); G=grids(D,gray,pg); B=lg._page_binary(gray)==0; lt=own.thick(B); ps=D.ps.get('page/%d'%pg,{}); HH={k:(v['height_sp']['median'] if v.get('height_sp') else None) for k,v in ps.items()}; hb=HH.get('black') or 1.25
        bb={o['subject']:o['detail'].get('bbox_page_px') for o in D.gb[pg]}
        for (pb,s),x in T.items():
            if pb!=pub or int(s.split('/')[1])!=pg or not 0<=x['his']<=8 or x['his']!=x['h']['pos'] or not bb.get(s): continue
            gl=G.get('cell/'+'/'.join(s.split('/')[1:5])); 
            if not gl: continue
            sp=(gl[-1]-gl[0])/4; b=bb[s]; bd=own.body(B,b,sp,lt); 
            if bd is None: c[pub,'no round ink']+=1; continue
            hol=holes(B,bd); hh=(HH.get('half') or hb+.12) if hol>.06 else hb; k,why=count(bd,sp,hh,lt)
            raw=(bd['mid']-gl[0])/(sp/2); boxp=((b[1]+b[3])/2-gl[0])/(sp/2)
            c[pub,'whole ink, middle: '+('his' if round(raw)==x['his'] else 'ELSEWHERE')]+=1
            c[pub,'box middle: '+('his' if round(boxp)==x['his'] else 'ELSEWHERE')]+=1
            if k==1:
                ok=round(raw)==x['his']; c[pub,'one head tall: '+('his' if ok else 'ELSEWHERE')]+=1
                if not ok: bad.append((pub[:3],x['where'],x['truth'],x['his'],round(raw,2),round(boxp,2),round(hol,2),round(float(bd['h']),2),s))
            else: c[pub,'told not one head: '+why]+=1
for k,v in sorted(c.items()): print(*k,v)
for b in bad: print('  ',*b)
