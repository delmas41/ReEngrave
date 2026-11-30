import sys,json,collections,numpy as np,pickle
from PIL import Image,ImageDraw
sys.path.insert(0,"/private/tmp/claude-501/trace-slash/tree")
from tools.omr.staged import cell_map as CM
OUT="/private/tmp/claude-501/trace-slash/"
LIB="/Users/seanjohnson/Desktop/ReEngrave/library/editions/"
PDF={"litolff":LIB+"beethoven/symphony-5-op67/beethoven--symphony-5-op67--henry-litolff-s-verlag-1870--imslp984073.pdf","brahms":LIB+"brahms/symphony-1-op68/brahms--symphony-1-op68--breitkopf-hartel-brahms--imslp317803.pdf"}
E=[("brahms",11,"11/0/10/8/15",[4656,2909,4682,2930],[4640,2908,4683,2943]),("brahms",16,"16/0/10/10/7",[4644,2766,4665,2790],[4625,2765,4667,2800]),("litolff",13,"13/0/8/15/5",[2512,1654,2530,1670],[2501,1654,2530,1675]),("litolff",6,"6/1/8/11/11",[2442,3201,2474,3275],[2443,3248,2476,3275])]
byp=collections.defaultdict(list)
for e in E: byp[(e[0],e[1])].append(e)
ims=[]
for (pl,pg),es in byp.items():
    pws=CM.load_prepared(PDF[pl],[pg])[0][0];b=pws.page.binary
    for _,_,name,hb,ca in es:
        x0=int(min(hb[0],ca[0]))-50;x1=int(max(hb[2],ca[2]))+50;y0=int(min(hb[1],ca[1]))-90;y1=int(max(hb[3],ca[3]))+60
        im=Image.fromarray(np.where(b[y0:y1,x0:x1]==0,0,255).astype(np.uint8)).convert("RGB");S=4
        im=im.resize((im.width*S,im.height*S),Image.NEAREST);d=ImageDraw.Draw(im)
        d.rectangle([(hb[0]-x0)*S,(hb[1]-y0)*S,(hb[2]-x0)*S,(hb[3]-y0)*S],outline=(255,128,0),width=3)
        d.rectangle([(ca[0]-x0)*S,(ca[1]-y0)*S,(ca[2]-x0)*S,(ca[3]-y0)*S],outline=(0,160,0),width=2)
        d.text((5,5),name,fill=(255,0,0));ims.append(im)
H=max(i.height for i in ims);W=sum(i.width for i in ims)+10*len(ims)
m=Image.new("RGB",(W,H),(200,200,200));x=0
for i in ims: m.paste(i,(x,0));x+=i.width+10
m.save(OUT+"extras.png");print(m.size)
