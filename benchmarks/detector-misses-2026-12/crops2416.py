import sys,json,fitz,numpy as np,cv2,os
WT='/Users/seanjohnson/Desktop/ReEngrave/.claude/worktrees/agent-a03cbe7c789404dd9'
OUT=WT+'/out/print/detector-misses-2416/'
PDF={'brahms':'/Users/seanjohnson/Desktop/ReEngrave/library/editions/brahms/symphony-1-op68/brahms--symphony-1-op68--breitkopf-hartel-brahms--imslp317803.pdf',
 'litolff':'/Users/seanjohnson/Desktop/ReEngrave/library/editions/beethoven/symphony-5-op67/beethoven--symphony-5-op67--henry-litolff-s-verlag-1870--imslp984073.pdf'}
_c={}
def page(plate,pg):
    k=(plate,pg)
    if k not in _c:
        _c.clear()
        pm=fitz.open(PDF[plate])[pg].get_pixmap(dpi=600,colorspace=fitz.csRGB)
        _c[k]=np.frombuffer(pm.samples,np.uint8).reshape(pm.height,pm.width,3).copy()
    return _c[k]
def crop(plate,pg,win,boxes,name,pad=0):
    im=page(plate,pg)
    x0,y0,x1,y1=[int(v) for v in win]
    c=im[max(0,y0):y1,max(0,x0):x1].copy()
    sc=1.0
    if c.shape[1]<700: sc=2.0
    c=cv2.resize(c,None,fx=sc,fy=sc,interpolation=cv2.INTER_CUBIC)
    for (r,col) in boxes:
        a=(int((r[0]-x0)*sc),int((r[1]-y0)*sc)); b=(int((r[2]-x0)*sc),int((r[3]-y0)*sc))
        cv2.rectangle(c,a,b,col,1)
    os.makedirs(OUT,exist_ok=True)
    cv2.imwrite(OUT+name,cv2.cvtColor(c,cv2.COLOR_RGB2BGR))
