import os, json, pathlib
os.environ["OMR_SURYA_KEEP_ALIVE"]="0"
import numpy as np
from tools.omr.staged import cell_map as CM, gather as G, page_strokes as PS, page_tremolo as PT
S="/private/tmp/claude-501/s/939606582134/scratchpad/t/"
PDF=pathlib.Path("library/editions/beethoven/symphony-5-op67/beethoven--symphony-5-op67--henry-litolff-s-verlag-1870--imslp984073.pdf")
rec=json.load(open(S+"record_p123.json")); obs=rec["observations"]
page=3
(pws, cells), = CM.load_prepared(PDF,[page],root=CM.ROOT_DEFAULT)
local=G._system_local(pws.staves); pm=PS.map_page(pws,cells,local,{})
ink=pm.assembly.canvas==0; sp=float(pm.sp)
thick=[float(getattr(s,"median_line_thickness_px",0) or 0) for s in pws.staves]; line_px=float(np.median([t for t in thick if t>0]))
gb=[o for o in obs if o["quantity"]=="glyph_box" and o["subject"].split("/")[1]=="3"]
def bx(o):
    b=o["detail"]["bbox_page_px"]; return (float(b[0]),float(b[1]),float(b[2]-b[0]),float(b[3]-b[1]))
heads=[bx(o) for o in gb if str(o["value"][0]).startswith("notehead")]
held=[bx(o) for o in gb if str(o["value"][0]) in G._DYNAMIC_LETTER_CLASSES or o["value"][0]=="beam" or str(o["value"][0]).startswith("flag")]
printed=(pws.page.binary==0)
stems=[(o,b) for o,b in PT.stems_of(pm.strokes) if 1555<b[0]<1570 and 1785<b[1]<1800]
print(stems)
for o,b in stems:
    read_ink=PT.lines_aside(ink,line_px,sp)
    got=G.stem_slashes(read_ink,b,sp,line_px,[],heads,own_rows=True)
    for s in got:
        if s.get('reason') is None:
            print('box',s['box'],'held_share',PT.held_share(s['box'],held),'end',PT.head_end_verdict(ink,b,float(s['y']),sp),'paper',PT.encloses_paper(printed,s['box'],sp))
# what held boxes overlap
sb=None
