import sys,json,collections
sys.path.insert(0,"/private/tmp/claude-501/trace-slash/tree")
from tools.omr.staged.record import STROKE_GLYPH_BASE
R="/Users/seanjohnson/Desktop/ReEngrave/library/_shared-records/lane-report-slices-20261127-night/"
G={"brahms":[(1,"glyph/11/1/9/0/13"),(2,"glyph/11/1/10/1/3"),(8,"glyph/16/0/10/7/6"),(9,"glyph/16/1/12/0/9"),(10,"glyph/11/1/9/0/10"),(11,"glyph/16/0/10/2/5"),(12,"glyph/16/0/11/1/9")],
   "litolff":[(3,"glyph/10/1/6/11/3"),(4,"glyph/13/1/2/11/7"),(5,"glyph/13/1/6/9/11"),(6,"glyph/13/1/10/11/5"),(7,"glyph/6/1/9/11/1")]}
for pl,gl in G.items():
    cells={"/".join(g.split("/")[1:5]):(t,g) for t,g in gl}
    boxst={}
    st={}
    for line in open(R+pl+"/observations.jsonl"):
        if '"glyph_strokes"' in line:
            o=json.loads(line)
            if o['subject'] in {g for _,g in gl}:
                boxst[o['subject']]=[(int(x),s) for x,s in zip(o['value'],(o['detail'].get('shares') or [1]*len(o['value'])))]
        elif '"quantity": "stroke"' in line:
            o=json.loads(line);p=o['subject'].split("/")
            if len(p)==6 and "/".join(p[1:5]) in cells and int(p[5])>=STROKE_GLYPH_BASE and int(p[5])<400000:
                st[("/".join(p[1:5]),int(p[5])-STROKE_GLYPH_BASE)]=o['detail']
    for t,g in gl:
        ck="/".join(g.split("/")[1:5])
        print("tile",t)
        for o,sh in boxst.get(g,[]):
            d=st.get((ck,o))
            if d is None: print("   cell stroke",o,"share in box",sh,"NO ROW");continue
            print("   cell stroke",o,"share in box",round(sh,2),"kind",d.get('kind'),"box",d.get('bbox') or d.get('stroke_box') or d.get('box'),"len_sp",d.get('length_spaces'),"page_stroke link",d.get('page_stroke'))
