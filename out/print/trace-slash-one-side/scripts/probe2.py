import sys,json,collections,numpy as np,csv
from scipy import ndimage as ndi
sys.path.insert(0,"/private/tmp/claude-501/trace-slash/tree")
from tools.omr.staged import cell_map as CM
OUT="/private/tmp/claude-501/trace-slash/"
LIB="/Users/seanjohnson/Desktop/ReEngrave/library/editions/"
PDF={"litolff":LIB+"beethoven/symphony-5-op67/beethoven--symphony-5-op67--henry-litolff-s-verlag-1870--imslp984073.pdf","brahms":LIB+"brahms/symphony-1-op68/brahms--symphony-1-op68--breitkopf-hartel-brahms--imslp317803.pdf"}
rows=[r for r in json.load(open(OUT+"probe_rows.json")) if r['written'] or r['tile'] in (7,9)]
# one claim per head: the one overlapping the box most
import pickle
strokes,claims=pickle.load(open(OUT+"sc.pkl","rb"))
def ov(a,b):
    ix=min(a[2],b[2])-max(a[0],b[0]);iy=min(a[3],b[3])-max(a[1],b[1]);return max(0,ix)*max(0,iy)
out=[]
bypage=collections.defaultdict(list)
for r in rows: bypage[(r['plate'],r['page'])].append(r)
for (pl,pg),rs in bypage.items():
    pws=CM.load_prepared(PDF[pl],[pg])[0][0]
    ink_full=(pws.page.binary==0);sp=float(np.median([s.line_spacing_px for s in pws.staves]))
    for r in rs:
        hb=r['box']
        cl=sorted([o for o in claims[(pl,pg)] if ov(o['detail']['area'],hb)>0],key=lambda o:-ov(o['detail']['area'],hb))
        for o in cl[:2]:
            d=o['detail'];a=d['area'];sb=d['stem_box'];sx0,sx1=sb[0],sb[0]+sb[2]
            x0=int(min(a[0],hb[0]))-4;x1=int(max(a[2],hb[2]))+4;y0=int(min(a[1],hb[1]))-4;y1=int(max(a[3],hb[3]))+4
            ink=ink_full[y0:y1,x0:x1].copy()
            # erase long horizontal runs (staff lines, ledger lines): rows' runs >= 2.6 sp across the whole padded crop width
            XX,YY=np.meshgrid(np.arange(x0,x1),np.arange(y0,y1))
            lab,n=ndi.label(ink,structure=np.ones((3,3)))
            (cx0,cy0,cx1,cy1)=d['centreline'];th=d['thickness_px']
            slope=(cy1-cy0)/(cx1-cx0) if cx1!=cx0 else 0
            yl=cy0+slope*(XX-cx0)
            band=(np.abs(YY-yl)<=th*0.6)&(XX>=a[0]-1)&(XX<=a[2]+1)&ink
            stemcols=(XX>=sx0-1)&(XX<=sx1+1)
            inbox=(XX>=hb[0])&(XX<=hb[2])&(YY>=hb[1])&(YY<=hb[3])
            box_ink=ink&inbox&~stemcols
            slash_L=band&(XX<sx0);slash_R=band&(XX>sx1)
            # box ink that is the slash's
            share=float((box_ink&band).sum()/max(1,box_ink.sum()))
            # slash ink both sides: how much of each side's slash ink the BOX holds
            hold_L=float((slash_L&inbox).sum()/max(1,slash_L.sum()));hold_R=float((slash_R&inbox).sum()/max(1,slash_R.sum()))
            # hole inside box: white components not touching the box border
            sub=~ink[(inbox.any(axis=1)),:][:,(inbox.any(axis=0))]
            lw,nw=ndi.label(sub)
            holes=0
            for k in range(1,nw+1):
                m=lw==k;ys,xs=np.nonzero(m)
                if ys.min()>0 and xs.min()>0 and ys.max()<m.shape[0]-1 and xs.max()<m.shape[1]-1 and m.sum()>=0.08*sp*sp: holes+=1
            out.append(dict(tile=r['tile'] or '-',glyph=r['glyph'],plate=pl,page=pg,cls=r['cls'],box=r['box'],claim_area=a,
                 slash_ink_L=int(slash_L.sum()),slash_ink_R=int(slash_R.sum()),box_ink=int(box_ink.sum()),share_of_box_ink_on_slash=round(share,2),
                 box_holds_slashL=round(hold_L,2),box_holds_slashR=round(hold_R,2),holes_in_box=holes))
            print(out[-1],flush=True)
json.dump(out,open(OUT+"probe2.json","w"))
w=csv.DictWriter(open(OUT+"probe_written_heads_on_slash_claims.csv","w"),fieldnames=list(out[0]));w.writeheader();w.writerows(out)
