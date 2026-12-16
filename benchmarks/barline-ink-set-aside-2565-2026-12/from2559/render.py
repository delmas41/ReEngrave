import sys,cv2
sys.path.insert(0,'.')
from tools.omr.preprocessing import render_page
pdf=sys.argv[1]; tag=sys.argv[2]
for p in map(int,sys.argv[3].split(',')):
    im=render_page(pdf,p,600)
    cv2.imwrite(f'{sys.argv[4]}/{tag}_p{p}.png', cv2.cvtColor(im.rgb, cv2.COLOR_RGB2BGR))
    cv2.imwrite(f'{sys.argv[4]}/{tag}_p{p}_bin.png', im.binary)
    print(tag,p,im.rgb.shape,im.skew_correction_deg)
