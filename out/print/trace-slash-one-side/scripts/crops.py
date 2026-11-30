import sys,json,collections,numpy as np
sys.path.insert(0,"/private/tmp/claude-501/trace-slash/tree")
from tools.omr.staged import cell_map as CM
LIB="/Users/seanjohnson/Desktop/ReEngrave/library/editions/"
PDF={"litolff":LIB+"beethoven/symphony-5-op67/beethoven--symphony-5-op67--henry-litolff-s-verlag-1870--imslp984073.pdf","brahms":LIB+"brahms/symphony-1-op68/brahms--symphony-1-op68--breitkopf-hartel-brahms--imslp317803.pdf"}
M=json.load(open("/Users/seanjohnson/Desktop/ReEngrave/.claude/worktrees/agent-ae5687ab12642caed/out/print/small-marks-claim/tremolo_or_note_12.manifest.json"))
bypage=collections.defaultdict(list)
for t in M['tiles']: bypage[(t['plate'],t['page'])].append(t)
OUT="/private/tmp/claude-501/trace-slash/"
for (pl,pg),ts in bypage.items():
    pws=CM.load_prepared(PDF[pl],[pg])[0][0]
    bin_=pws.page.binary; rgb=pws.page.rgb
    print(pl,pg,bin_.shape,rgb.shape,bin_.dtype,bin_.max(),flush=True)
    for t in ts:
        b=t['page_box'];x0=int(b[0])-60;x1=int(b[2])+60;y0=int(b[1])-80;y1=int(b[3])+80
        np.savez_compressed(OUT+f"crop_{t['tile']}.npz",binary=bin_[max(0,y0):y1,max(0,x0):x1],rgb=rgb[max(0,y0):y1,max(0,x0):x1],origin=np.array([max(0,x0),max(0,y0)]),sp=np.median([s.line_spacing_px for s in pws.staves]))
