import json, sys, collections, importlib, numpy as np
from PIL import Image, ImageDraw, ImageFont
SC="/private/tmp/claude-501/s/939606582134/scratchpad/"
sys.path.insert(0, SC+"l2582")
C=importlib.import_module("count4")
R=json.load(open(SC+"l2578/trace.json")); B={b["subj"]:b for b in R["boxes"]}
T=collections.defaultdict(list)
for n in R["truth"]: T[(n["plate"],n["page"],tuple(n["key"]),n["t"])].append(n)
one,two,bad=[],[],[]
for k,ns in T.items():
    if k[0]!="litolff": continue
    for a in ns:
        for b in ns:
            if a is b or a["pos"]>=b["pos"]: continue
            if not (b["pos"]-a["pos"]==2 and abs(a["x"]-b["x"])<0.6*a["u"]): continue
            if a["verdict"]=="right" and b["verdict"]=="right":
                ba=[B[s] for s in a["boxes"] if s in B and B[s]["fate"]=="written"]; bb=[B[s] for s in b["boxes"] if s in B and B[s]["fate"]=="written"]
                if len(ba)==1 and len(bb)==1 and ba[0]["subj"]!=bb[0]["subj"]:
                    r=C.count(a["plate"],a["page"],a["key"],[ba[0]["box"],bb[0]["box"]],a["u"]).get("k")
                    (two if r==2 else one).append((a,b,r))
            else: bad.append((a,b,None))
RAS={}
def ras(p):
    if p not in RAS: RAS[p]=np.asarray(np.load(SC+"rgb_litolff_%d.npy"%p,mmap_mode="r"))
    return RAS[p]
def tile(a,b,z=3):
    im=ras(a["page"]); H,W=im.shape[:2]; u=a["u"]
    top=a["y"]-a["pos"]*u/2.0           # the staff's top line at the note
    y0=int(max(0,min(top-3.5*u,a["y"]-3*u))); y1=int(min(H,max(top+7.5*u,b["y"]+3*u)))
    x=a["x"]; x0=int(max(0,x-6*u)); x1=int(min(W,x+6*u))
    ink=(im[int(top-3):int(top+4),:,:].min(axis=2)<128).any(axis=0)   # the top line's row band
    run=0; xl=x0
    for xx in range(int(x),0,-1):       # walk left along the line to the system's left end
        if ink[xx]: run=0; xl=xx
        else:
            run+=1
            if run>3*u: break
    s0=int(max(0,xl-0.8*u)); s1=int(min(x0,xl+8*u))
    gap=np.full((y1-y0,10,3),255,np.uint8)
    parts=[im[y0:y1,s0:s1],gap,im[y0:y1,x0:x1]] if s1-s0>2*u else [im[y0:y1,x0:x1]]
    t=Image.fromarray(np.concatenate(parts,axis=1))
    return t.resize((t.width*z,t.height*z),Image.LANCZOS)
def font(n):
    try: return ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc",n)
    except Exception: return ImageFont.load_default()
def sheet(items,title,lines,path,cols=3):
    ts=[tile(a,b) for a,b,_ in items]; w=max(t.width for t in ts)+40; h=max(t.height for t in ts)+70
    rows=(len(ts)+cols-1)//cols; head=70+34*len(lines)
    S=Image.new("RGB",(cols*w+20,head+rows*h+20),"white"); d=ImageDraw.Draw(S)
    d.text((20,14),title,fill="black",font=font(38))
    for i,l in enumerate(lines): d.text((20,66+34*i),l,fill="black",font=font(26))
    key=[]
    for i,(t,(a,b,r)) in enumerate(zip(ts,items)):
        cx=20+(i%cols)*w; cy=head+(i//cols)*h
        d.text((cx,cy),"%d   %s"%(i+1,a["where"]),fill="black",font=font(28)); S.paste(t,(cx,cy+40))
        key.append("%d\t%s\tp%d\the has %s + %s\tfile: %s (%s) + %s (%s)\tcounter said %s"%(i+1,a["where"],a["page"],a["pitch"],b["pitch"],a.get("got"),a["verdict"],b.get("got"),b["verdict"],r))
    S.save(path); open(path.replace(".png",".KEY.txt"),"w").write("\n".join(key)+"\n"); print(path,S.size,len(items))
import random; random.seed(17); random.shuffle(two)
OUT=sys.argv[1]
seen=set(); bad2=[]
for a,b,r in sorted(bad,key=lambda t:(t[0]["page"],t[0]["where"])):
    k=(a["where"],a["pitch"],b["pitch"])
    if k not in seen: seen.add(k); bad2.append((a,b,r))
print("one/none",len(one),"two",len(two),"bad",len(bad2))
L="Litolff pages 2-3. The print only: nothing is drawn on any tile. Left of the gap: the staff's clef and key."
sheet(one[:21],"Touching heads 1: a third on one stem that our counter takes for ONE head",[L,"You have two notes in each; the file writes both right. Only the head counter is fooled."],OUT+"/touching_heads_1_counted_as_one.png")
sheet(two[:21],"Touching heads 2: a third on one stem that our counter does see as two",[L,"For comparison: the same kind of pair, counted right."],OUT+"/touching_heads_2_counted_as_two.png")
sheet(bad2[:21],"Touching heads 3: a third on one stem where the file is wrong or a note is missing",[L,"By your answers at least one of the two notes is written wrong or not written."],OUT+"/touching_heads_3_wrong_or_lost.png")
