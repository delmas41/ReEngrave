import os
from PIL import Image, ImageDraw
im = Image.open("/private/tmp/claude-501/s5f/p8.png").convert("RGB")
X0, Y0, X1, Y1, S = 1700, 1170, 1900, 1335, 4
c = im.crop((X0, Y0, X1, Y1)).resize(((X1 - X0) * S, (Y1 - Y0) * S), Image.NEAREST)
d = ImageDraw.Draw(c)


def box(b, col):
    d.rectangle([(b[0] - X0) * S, (b[1] - Y0) * S, (b[2] - X0) * S, (b[3] - Y0) * S], outline=col, width=2)


box([1816, 1254, 1842, 1271], (255, 140, 0))   # the half note's head box (detector, noteheadBlackOnLine)
box([1786, 1242, 1821, 1315], (31, 111, 235))  # page stroke 2823: sharp fused to "i" and the accent of "u"
out = "/Users/seanjohnson/Desktop/ReEngrave/.claude/worktrees/agent-ae6b36bd9c84ef1b8/out/print/fused-sharp-p8"
os.makedirs(out, exist_ok=True)
c.save(out + "/litolff_p8_bar93_head_orange_stroke2823_blue.png")
print(c.size)
