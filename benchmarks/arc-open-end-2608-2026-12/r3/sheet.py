"""Twelve crops nearest the t boundary (six where his slur ends on the note its tip has just passed, six where it goes on to the next note), one staff each,
the whole slur and both candidate notes in view, NOTHING of ours drawn, enlarged x2. Blind letters in a shuffled order; the key is a separate file."""
import json, random
from PIL import Image, ImageDraw, ImageFont
S="/private/tmp/claude-501/s/939606582134/scratchpad/l2608r3"; R2="/private/tmp/claude-501/s/939606582134/scratchpad/l2608r2/out"
sys_=__import__("sys"); sys_.path.insert(0,"/Users/seanjohnson/Desktop/ReEngrave/.claude/worktrees/agent-a28684e9c3c2def71")
from tools.omr.staged import bar_truth as BT
cases=[("litolff",4,"Violin",7,"104-104","right",71,"covers"),("litolff",4,"Violin",7,"106-106","right",86,"covers"),("litolff",2,"Violin I",7,"38-38","right",28,"covers"),
("litolff",2,"Violin I",7,"42-42","right",45,"covers"),("litolff",4,"Viola",9,"107-107","right",93,"covers"),("brahms",1,"Flute",0,"12-12","left",179,"covers"),
("litolff",4,"Cello",9,"88-89","right",69,"next"),("litolff",4,"Violin",6,"90-93","right",94,"next"),("litolff",2,"Violin I",7,"43-43","left",48,"next"),
("brahms",1,"Bassoon",3,"11-12","right",167,"next"),("brahms",1,"Cello",12,"8-8","left",22,"next"),("brahms",4,"Violin",9,"69-69","right",98,"next")]
rows={(r['plate'],r['page'],r['ordinal'],r['side']):r for r in json.load(open(S+"/ends.json"))}
truth={}
random.seed(2608); order=list(range(12)); random.shuffle(order)
key=[]; tiles=[]
bypage={}
for c in cases: bypage.setdefault((c[0],c[1]),[]).append(c)
boxes={}
for (pl,pg),cs in bypage.items():
    rec=json.load(open("%s/%s.p%d.on.result.json"%(R2,pl,pg)))["record"]
    arcs={int(o["detail"]["ordinal"]):o["detail"] for o in rec["observations"] if o["quantity"]=="page_arc" and o["detail"].get("ordinal") is not None}
    tb={(b["place"]["system"],b["place"]["staff"]):b["place"]["cell_box_page_px"] for b in BT.load_truth(pl).get((pl,pg),[])}
    for c in cs:
        d=arcs[c[6]]; r=rows[(pl,pg,c[6],c[5])]
        sp=float(d["space_page_px"]); bb=d["bbox_page_px"]
        cell=tb[(r["sys"],r["staff_i"])]
        xs=[bb[0],bb[2]]+[k for e in r["staff_events"] for k in ((e["ink"] or e["box"])[0],(e["ink"] or e["box"])[2]) if abs(e["cx"]-r["tip"][0])<6*sp]
        x0=int(min(bb[0],min(xs))-2*sp) if False else int(bb[0]-2.5*sp); x1=int(bb[2]+2.5*sp)
        # both candidate notes in view: the note passed and the next one outward
        near=[e for e in r["staff_events"] if abs(e["cx"]-r["tip"][0])<5*sp]
        if near:
            x0=min(x0,int(min((e["ink"] or e["box"])[0] for e in near)-1.5*sp)); x1=max(x1,int(max((e["ink"] or e["box"])[2] for e in near)+1.5*sp))
        y0=int(min(bb[1],cell[1])-1.0*sp); y1=int(max(bb[3],cell[3])+0.5*sp)
        boxes[c]=(x0,y0,x1,y1)
for n,c in enumerate(cases):
    x0,y0,x1,y1=boxes[c]
    img=Image.open("%s/pages/%s.p%d.png"%(S,c[0],c[1])).crop((x0,y0,x1,y1))
    img=img.resize((img.width*2,img.height*2),Image.LANCZOS)
    L="ABCDEFGHIJKL"[order.index(n)]
    img.save("%s/sheet/%s.png"%(S,L)); tiles.append((L,img))
    key.append("%s = %s p%d %s (staff %d) bar %s, the slur's %s end; his answer: %s" % (L,c[0],c[1],c[2],c[3],c[4],c[5],"ends on the note its tip has just passed" if c[7]=="covers" else "goes on to the next note"))
tiles.sort()
W=max(t[1].width for t in tiles); H=sum(t[1].height+60 for t in tiles)
sheet=Image.new("L",(W+40,H+20),255); dr=ImageDraw.Draw(sheet)
try: f=ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc",40)
except Exception: f=None
y=10
for L,t in tiles:
    dr.text((20,y),L,fill=0,font=f); sheet.paste(t,(20,y+50)); y+=t.height+60
sheet.save(S+"/sheet/sheet_A-L.png")
open(S+"/sheet/KEY-not-for-the-sheet.txt","w").write("\n".join(sorted(key))+"\n")
print("\n".join(sorted(key)))
