import json,pickle,numpy as np
from PIL import Image,ImageDraw
OUT="/private/tmp/claude-501/trace-slash/"
M=json.load(open("/Users/seanjohnson/Desktop/ReEngrave/.claude/worktrees/agent-ae5687ab12642caed/out/print/small-marks-claim/tremolo_or_note_12.manifest.json"))
strokes,claims=pickle.load(open(OUT+"sc.pkl","rb"))
def ov(a,b):
    ix=min(a[2],b[2])-max(a[0],b[0]);iy=min(a[3],b[3])-max(a[1],b[1]);return max(0,ix)*max(0,iy)
tiles=[]
for t in M['tiles']:
    pl,pg=t['plate'],t['page'];hb=t['page_box']
    z=np.load(OUT+f"crop_{t['tile']}.npz");ox,oy=z['origin'];bn=z['binary'];sp=float(z['sp'])
    pad=[hb[0]-3,hb[1]-3,hb[2]+3,hb[3]+3]
    cl=[o for o in claims[(pl,pg)] if ov(o['detail']['area'],pad)>0]
    print("=== tile",t['tile'],pl,pg,"sp",round(sp,1),"headbox",[round(v) for v in hb],"w,h",round(hb[2]-hb[0]),round(hb[3]-hb[1]))
    img=Image.fromarray(np.where(bn==0,0,255).astype(np.uint8)).convert("RGB")
    S=5;img=img.resize((img.width*S,img.height*S),Image.NEAREST);d=ImageDraw.Draw(img)
    def R(b,c,w=2):
        d.rectangle([(b[0]-ox)*S,(b[1]-oy)*S,(b[2]-ox)*S,(b[3]-oy)*S],outline=c,width=w)
    R(hb,(255,128,0),3)
    for o in cl:
        dd=o['detail'];a=dd['area'];sb=dd['stem_box']
        print("  claim area",a,"centre",dd['centreline'],"stem_box",sb,"strokes",dd['page_strokes'],"ang",dd['angle_deg'],"thick",dd['thickness_px'])
        R(a,(0,160,0),2)
        R([sb[0],sb[1],sb[0]+sb[2],sb[1]+sb[3]],(220,0,0),1)
        for i in dd['page_strokes']:
            k,b,th,ln,an,comp=strokes[(pl,pg,i)]
            print("     stroke",i,k,[round(v) for v in b],"th",th,"len",ln,"ang",an,"comp",comp,
                  "side","L" if b[2]<=sb[0]+1 else "R" if b[0]>=sb[0]+sb[2]-1 else "ACROSS")
            R(b,(0,0,255),1)
        # nearby unclaimed strokes
        for (q,p,i),(k,b,th,ln,an,comp) in strokes.items():
            if q==pl and p==pg and i not in dd['page_strokes'] and ov(b,a)>0 and i!=dd['stem']:
                print("     other-in-area",i,k,[round(v) for v in b],"th",th,"len",ln,"comp",comp)
                R(b,(160,0,160),1)
    img.save(OUT+f"ov_{t['tile']}.png")
