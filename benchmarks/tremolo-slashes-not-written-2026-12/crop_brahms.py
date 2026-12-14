import os, glob, pathlib
os.environ["OMR_SURYA_KEEP_ALIVE"]="0"
import numpy as np
from PIL import Image, ImageDraw
from tools.omr.staged import cell_map as CM
PDF=pathlib.Path(glob.glob('library/editions/brahms/**/*imslp317803.pdf',recursive=True)[0])
(pws,cells),=CM.load_prepared(PDF,[1],root=CM.ROOT_DEFAULT)
img=(pws.page.binary==0)
cx,cy=4630,5800
best=min(pws.staves,key=lambda s:abs(np.mean(s.line_ys)-cy)); sx0=int(getattr(best,'x_start',getattr(best,'x0',0)) or 0)
y0,y1=5640,5960; x0,x1=4430,4800
bar=Image.fromarray(np.where(img[y0:y1,x0:x1],0,255).astype('uint8')).convert('RGB')
clef=Image.fromarray(np.where(img[y0:y1,sx0:sx0+200],0,255).astype('uint8')).convert('RGB')
d=ImageDraw.Draw(bar); d.rectangle([4606-x0,5722-y0,4650-x0,5770-y0],outline=(220,0,0),width=1)
cv=Image.new('RGB',(clef.width+10+bar.width,bar.height),'white'); cv.paste(clef,(0,0)); cv.paste(bar,(clef.width+10,0))
cv=cv.resize((cv.width*2,cv.height*2)); cv.save('out/print/2501/B1_Brahms_timp21.png'); print(cv.size, sx0)
