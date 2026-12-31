import sys; sys.path.insert(0,'/private/tmp/claude-501/s/856574397030/scratchpad/probeEI')
from r4 import *
L,HD=pickle.load(open(S+'probeEI/r4.pkl','rb'))
def find(w,t,pl=None): return [i for i,c in enumerate(C) if c['where']==w and abs(float(eval(str(c['t'])))-t)<.01 and HD[i]]
rows=[]
for spec in [a.split('@') for a in sys.argv[2:]]:
    ims=[]
    for one in spec[1].split(','):
        w,t=one.split(':')
        for i in find(spec[0]+' bar '+w,float(t))[:1]:
            c=C[i]; P=page('Brahms' if c['pl']=='brahms' else 'Litolff',c['p'][0]); sp=c['sp']; x,y=int(c['cx']),int(c['ey']); s=c['side']
            a,b=(y-int(5.5*sp),y+int(2*sp)) if s<0 else (y-int(2*sp),y+int(5.5*sp))
            im=cv2.resize(P[a:b,x-int(2.2*sp):x+int(2.2*sp)],(330,560)); im=cv2.cvtColor(im,cv2.COLOR_GRAY2BGR)
            cv2.putText(im,f"{w}:{t} his{c['his']} o{[h['pos'] for h in HD[i]]}",(3,16),0,.42,(0,0,255),1); ims.append(im)
            print(one,i,'links',[(C[b if a==i else a]['where'].split()[-1],C[b if a==i else a]['t'],n) for a,b,k,n in L if i in(a,b) and n>.88 and k==0][:9])
    rows.append(np.hstack(ims+[np.full((560,330,3),255,np.uint8)]*(7-len(ims))))
cv2.imwrite(sys.argv[1],np.vstack(rows))
