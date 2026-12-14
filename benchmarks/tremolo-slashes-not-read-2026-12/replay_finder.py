import os, sys, json, pathlib, pickle
os.environ["OMR_SURYA_KEEP_ALIVE"]="0"
import numpy as np
from tools.omr.staged import cell_map as CM, gather as G, page_strokes as PS, page_tremolo as PT
S="/private/tmp/claude-501/s/939606582134/scratchpad/t/"
PDF=pathlib.Path("library/editions/beethoven/symphony-5-op67/beethoven--symphony-5-op67--henry-litolff-s-verlag-1870--imslp984073.pdf")
rec=json.load(open(S+"record_p123.json")); obs=rec["observations"]
out={}
calls=[]
orig=G.stem_slashes
def wrap(ink, box, *a, **k):
    r=orig(ink, box, *a, **k)
    calls.append((tuple(box), r))
    return r
G.stem_slashes=wrap
for page in (2,3):
    (pws, cells), = CM.load_prepared(PDF,[page],root=CM.ROOT_DEFAULT)
    local=G._system_local(pws.staves)
    pm=PS.map_page(pws,cells,local,{})
    prows=[o for o in obs if o["quantity"]=="page_stroke" and o["subject"]=="page/%d"%page]
    rb={o["detail"]["ordinal"]:[int(v) for v in o["detail"]["bbox_page_px"]] for o in prows}
    mine={i:[int(st.box[0]),int(st.box[1]),int(st.box[0]+st.box[2]),int(st.box[1]+st.box[3])] for i,st in enumerate(pm.strokes)}
    bad=sum(1 for i,b in mine.items() if rb.get(i)!=b)
    print("page",page,"strokes",len(mine),"differ from record",bad, flush=True)
    ink=pm.assembly.canvas==0
    sp=float(pm.sp)
    thick=[float(getattr(s,"median_line_thickness_px",0) or 0) for s in pws.staves]
    line_px=float(np.median([t for t in thick if t>0]))
    gb=[o for o in obs if o["quantity"]=="glyph_box" and o["subject"].split("/")[1]==str(page)]
    def bx(o):
        b=o["detail"]["bbox_page_px"]; return (float(b[0]),float(b[1]),float(b[2]-b[0]),float(b[3]-b[1]))
    heads=[bx(o) for o in gb if str(o["value"][0]).startswith("notehead")]
    held=[bx(o) for o in gb if str(o["value"][0]) in G._DYNAMIC_LETTER_CLASSES or o["value"][0]=="beam" or str(o["value"][0]).startswith("flag")]
    printed=(pws.page.binary==0)
    stems=PT.stems_of(pm.strokes)
    calls.clear()
    slashes,reasons=PT.read_page(ink,stems,heads,sp,line_px,held,printed)
    print(" claims",len(slashes),"reasons",reasons, flush=True)
    out[page]=dict(slashes=[{k:v for k,v in s.items() if k in("box","stem","angle_deg","thickness_ratio")} for s in slashes],
                   calls=[(list(b),[{k:(v if not isinstance(v,np.generic) else v.item()) for k,v in r.items() if k in("reason","angle_deg","left_reach","right_reach","thickness_ratio","residual_spaces","y","box","centreline","thickness_px")} for r in res]) for b,res in calls],
                   stems={o:list(b[1]) for o,b in stems} if False else {o:[float(x) for x in b] for o,b in stems})
    # also keep ink crops later
    np.save(S+"ink_p%d.npy"%page, np.packbits(ink)); json.dump(list(ink.shape),open(S+"ink_p%d.shape"%page,"w"))
    json.dump(dict(sp=sp,line_px=line_px),open(S+"sp_p%d.json"%page,"w"))
json.dump(out,open(S+"replay.json","w"))
print("done")
