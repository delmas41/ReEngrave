import os, sys, json, pathlib
os.environ["OMR_SURYA_KEEP_ALIVE"]="0"
import numpy as np
from tools.omr.staged import cell_map as CM, gather as G, page_strokes as PS, page_tremolo as PT
S="/private/tmp/claude-501/s/939606582134/scratchpad/t/"
PDF=pathlib.Path("library/editions/beethoven/symphony-5-op67/beethoven--symphony-5-op67--henry-litolff-s-verlag-1870--imslp984073.pdf")
rec=json.load(open(S+"record_p123.json")); obs=rec["observations"]
cut=float(sys.argv[1]); pages=[int(p) for p in sys.argv[2].split(",")]
res={}
for page in pages:
    (pws, cells), = CM.load_prepared(PDF,[page],root=CM.ROOT_DEFAULT)
    local=G._system_local(pws.staves); pm=PS.map_page(pws,cells,local,{})
    ink=pm.assembly.canvas==0; sp=float(pm.sp)
    thick=[float(getattr(s,"median_line_thickness_px",0) or 0) for s in pws.staves]
    line_px=float(np.median([t for t in thick if t>0]))
    gb=[o for o in obs if o["quantity"]=="glyph_box" and o["subject"].split("/")[1]==str(page)]
    def bx(o):
        b=o["detail"]["bbox_page_px"]; return (float(b[0]),float(b[1]),float(b[2]-b[0]),float(b[3]-b[1]))
    heads=[bx(o) for o in gb if str(o["value"][0]).startswith("notehead")]
    held=[bx(o) for o in gb if str(o["value"][0]) in G._DYNAMIC_LETTER_CLASSES or o["value"][0]=="beam" or str(o["value"][0]).startswith("flag")]
    printed=(pws.page.binary==0); stems=PT.stems_of(pm.strokes)
    out={}
    for c in (0.35,cut):
        G.STEM_SLASH_MIN_REACH_SPACES=c
        sl,reasons=PT.read_page(ink,stems,heads,sp,line_px,held,printed)
        out[c]=sorted([[round(v) for v in s["box"]] for s in sl])
    new=[b for b in out[cut] if b not in out[0.35]]
    print("page",page,"cut",cut,"claims at 0.35:",len(out[0.35]),"at",cut,":",len(out[cut]),"new:",new, flush=True)
    res[page]=new
json.dump(res,open(S+"newcut_%s.json"%sys.argv[1],"w"))
