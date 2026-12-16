import sys,os,pickle; sys.path.insert(0,'.'); sys.path.insert(0,'/Users/seanjohnson/Desktop/ReEngrave/.claude/worktrees/agent-a2512009ec45bdfa4')
import cv2,numpy as np
from nz import *
exec(open('eval_ns.py').read().split("right=wrong")[0].split("res=pickle")[0]) if False else None
INST_TRUTH={(137,0):['V.I.','V.II.','Viole','Celli','C.B.'],(140,2):['Ob.','Fag.','V.I.','V.II.','Viole','Cel.','C.B.'],(141,0):['Fl.I.','Fl.II.','Ob.','Cl.','Fag.'],(142,0):['Picc.'],
(142,1):[None]*6+['Cor.1.2.','Cor.3.4.','Tr.F','2.Tr.ten.','Tr.basso','Timp.Des As'],(143,0):['Pic.','Cl.','Cor.1.2.','Cor.3.4.','Tr.','2.Tr.ten.','Tr.basso','Timp.'],(143,1):['Pic.','Cl.'],(144,1):['Pic.']}
res=pickle.load(open('run_ns2.pkl','rb'))
items=[]
for k,t in INST_TRUTH.items():
    for i,n in enumerate(t):
        if n: items.append(('tch',k,i,n))
items.append(('lit',(4,0),10,'(not counted: a name on the Litolff plate)'))
tiles=[];key=[]
F=cv2.FONT_HERSHEY_SIMPLEX; pages={}
for n,(name,k,i,printed) in enumerate(items,1):
    S=staves(load(name))[k]; st=S[i]; sp=st['sp']
    if (name,k[0]) not in pages: pages={(name,k[0]):cv2.cvtColor(render_page(PDFS[name],k[0],dpi=600).rgb,cv2.COLOR_RGB2GRAY)}
    g=pages[(name,k[0])]
    from zone import xref_of
    xr=xref_of(S); left=NA_left=xr
    x0=int(xr-1*sp);x1=int(xr+15*sp); y0=int(st['top']-4.2*sp); y1=int(st['top']+2.0*sp)
    c=cv2.cvtColor(g[max(0,y0):y1,x0:x1],cv2.COLOR_GRAY2BGR); c=cv2.resize(c,(480,int(480*c.shape[0]/c.shape[1])),interpolation=cv2.INTER_AREA)
    c=cv2.copyMakeBorder(c,70,6,6,6,cv2.BORDER_CONSTANT,value=(255,255,255))
    cv2.putText(c,str(n),(10,58),F,2.0,(0,0,0),4)
    tiles.append(c)
    r=res.get((name,k),{}).get(i)
    key.append(f"{n:2d}  {name} p{k[0]}/s{k[1]} staff {i}  printed (my look): {printed}   lane read: {(r or {}).get('name')!r}  instrument: {(r or {}).get('instrument')}  (surya {(r or {}).get('surya')!r}, tesseract {(r or {}).get('tesseract')!r})")
h=max(t.shape[0] for t in tiles); W=492
rows=[]
for a in range(0,len(tiles),5):
    row=[cv2.copyMakeBorder(t,0,h-t.shape[0],0,0,cv2.BORDER_CONSTANT,value=(255,255,255)) for t in tiles[a:a+5]]
    while len(row)<5: row.append(np.full((h,W,3),255,np.uint8))
    rows.append(np.hstack(row))
sheet=np.vstack(rows)
os.makedirs(os.path.expanduser('~/Desktop/ReEngrave-manager-briefs/2026-12-14/2542-sheets'),exist_ok=True)
out=os.path.expanduser('~/Desktop/ReEngrave-manager-briefs/2026-12-14/2542-sheets/2542_names_above_the_staff_print_only.png')
cv2.imwrite(out,sheet); print(sheet.shape)
open(out.replace('_print_only.png','_key.txt'),'w').write("Lane 2.542 sheet key. Sheet: 2542_names_above_the_staff_print_only.png. Print only, nothing drawn. Each tile: the left end of one staff (Tchaikovsky 4 scherzo, Jurgenson, pdf page/system), its top line near the bottom of the tile; the name printed above it is the thing read. 'printed' is MY look at the print (labelled ours); 'lane read' is the lane's reading with the new flag ON. Tile 36 is the one name the lane filed on the Litolff/Brahms system starts.\n"+'\n'.join(key)+'\n')
