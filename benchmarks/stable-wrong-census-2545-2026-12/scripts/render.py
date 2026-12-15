"""Render the truth pages at 600 dpi with the pipeline's own render_page, saved as PNG (print only)."""
import sys
sys.path.insert(0,'/Users/seanjohnson/Desktop/ReEngrave/.claude/worktrees/agent-af1b59c68677641cc')
from tools.omr.preprocessing import render_page
from PIL import Image
import numpy as np
L='/Users/seanjohnson/Desktop/ReEngrave/library/editions/'
P={'litolff':L+'beethoven/symphony-5-op67/beethoven--symphony-5-op67--henry-litolff-s-verlag-1870--imslp984073.pdf',
   'brahms':L+'brahms/symphony-1-op68/brahms--symphony-1-op68--breitkopf-hartel-brahms--imslp317803.pdf'}
S='/private/tmp/claude-501/s/939606582134/scratchpad/w/'
for pl,pg in (('litolff',2),('litolff',3),('brahms',1)):
    img=render_page(P[pl],pg,dpi=600)
    a=img.rgb; print(pl,pg,a.shape,a.dtype)
    Image.fromarray(a).save(S+'%s_p%d.png'%(pl,pg))
