import sys; sys.path.insert(0,'/private/tmp/claude-501/s/856574397030/scratchpad/probeEI')
from r5 import *
L,HD=pickle.load(open(S+'probeEI/r4.keep.pkl','rb'))
for nm,w,t in (('1_flutes_54','Flutes bar 54',0),('2_bassoon_298','Bassoon bar 298',0),('3_violin_224','Violin bar 224',0),('4_horn_274','Horn bar 274',0),('5_violin_277','Violin bar 277',0),('6_viola_168_question','Viola bar 168',0)):
    i=[i for i,c in enumerate(C) if c['where']==w and float(c['t'])==t and HD[i] and any(x['his']!=x['h']['pos'] for x in c['items'])][0]; c=C[i]; sp=c['sp']; pub='Brahms' if c['pl']=='brahms' else 'Litolff'
    g=page(pub,c['p'][0]); k=(c['pl'],)+tuple(c['p'][:3]); Ln=lines[k]
    up=lines.get(k[:3]+(k[3]-1,)); dn=lines.get(k[:3]+(k[3]+1,)); y0=int((up[0] if up else Ln[0]-6*sp)-sp); y1=int((dn[-1] if dn else Ln[-1]+6*sp)+sp)
    im=cv2.cvtColor(g[y0:y1],cv2.COLOR_GRAY2BGR); x=int(c['cx'])
    for b in c['box']: cv2.rectangle(im,(int(b[0])-3,int(b[1])-3-y0),(int(b[2])+3,int(b[3])+3-y0),(0,0,255),2)
    ink=np.where((g[int(Ln[0]):int(Ln[-1])]<128).sum(0)>.02*4*sp)[0]; run=np.convolve((g[int(Ln[0]):int(Ln[-1])]<128).mean(0)>.03,np.ones(200),'same'); left=int(np.argmax(run>190))-100
    head=im[:,max(0,left):left+int(11*sp)]; a=im[:,max(0,x-int(17*sp)):x+int(17*sp)]
    if x-17*sp<left+11*sp: o=im[:,max(0,left):x+int(17*sp)]
    else: o=np.hstack([head,np.full((im.shape[0],24,3),200,np.uint8),a])
    cv2.imwrite('out/print/step-off-1230/%s.png'%nm,o); print(nm,o.shape,c['p'])
