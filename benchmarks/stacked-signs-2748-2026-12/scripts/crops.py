"""the print of one staff: its clef and key at the left, then the bar, with the staves above and below; one thin box on the sign; nothing else drawn"""
from own6 import *; import PIL.Image,PIL.ImageDraw
OUT='/Users/seanjohnson/Desktop/ReEngrave/.claude/worktrees/agent-a9d7314a401c88bc4/out/print/stacked-signs-1230/'; os.makedirs(OUT,exist_ok=True)
pp,ans,dbg=pickle.load(open(S+'own6A.pkl','rb'))
# (mark, file, sign box in spaces left of the heads: x0,x1, above, below the note's height) read off the print by eye
W=[('glyph/19/1/1/4/10','1-read-brahms-oboe-bar366-lower-natural',-2.15,-1.25,1.75,1.75),('glyph/14/1/9/3/2','2-read-brahms-viola-bar276-lower-sharp',-2.6,-1.5,1.7,1.7),('glyph/5/0/2/10/8','3-read-litolff-clarinet-bar155-lower-sharp',-2.4,-1.2,1.7,1.7),('glyph/5/1/8/12/5','4-read-litolff-violin-bar170-natural',-2.1,-1.15,1.8,1.9),('glyph/5/1/3/12/1','5-not-read-litolff-bassoon-bar170-natural',-1.0,-.15,2.05,1.0),('glyph/19/1/9/0/12','6-not-read-brahms-violin-bar362-flat',-1.35,-.4,2.0,.85)]
for mk,fn,a,b,u,d in W:
    n=[n for n in pp if n['mark']==mk][0]; ink,_=pop.img(n['pub'],n['page']); sp=n['sp']; p=mk.split('/')
    Ls=sorted(CLo[(n['pub'],n['page'],n['sys'],n['staff'],n['cell'])]); top,bot=int(Ls[0]-13*sp),int(Ls[-1]+13*sp)
    band=ink[int(Ls[0]):int(Ls[-1])]; frac=band.mean(0); r=np.nonzero(frac>.1)[0]; x0=int(r[0]-1.2*sp) if len(r) else 0
    bx0,bx1=int(n['lx']-11*sp),int(n['lx']+9*sp); y0,y1=int(n['y']-u*sp),int(n['y']+d*sp); X0,X1=int(n['lx']+a*sp),int(n['lx']+b*sp)
    cv=lambda xa,xb:PIL.Image.fromarray((~(ink[max(0,top):bot,max(0,xa):xb]>0)*255).astype('uint8')).convert('RGB')
    bar=cv(bx0,bx1); ImageDraw=PIL.ImageDraw.Draw(bar); oy=max(0,top); ox=max(0,bx0); ImageDraw.rectangle([X0-ox-3,y0-oy-3,X1-ox+3,y1-oy+3],outline=(220,0,0),width=2)
    if bx0<=x0+15.5*sp: im=cv(x0,bx1); q=PIL.ImageDraw.Draw(im); q.rectangle([X0-max(0,x0)-3,y0-oy-3,X1-max(0,x0)+3,y1-oy+3],outline=(220,0,0),width=2)
    else:
        h=cv(x0,int(x0+15.5*sp)); im=PIL.Image.new('RGB',(h.width+40+bar.width,bar.height),'white'); im.paste(h,(0,0)); im.paste(bar,(h.width+40,0))
    im.save(OUT+fn+'.png'); print(fn,im.size)
