"""a 'dot' that is the end of a stem past a tremolo slash or a head: on some note's stem line, no white between"""
import sys,glob,numpy as np; L='/private/tmp/claude-501/s/939606582134/scratchpad/l2719/'; sys.path.insert(0,L); from both2 import *
REF=pickle.load(open(L+'refused.pkl','rb')); PG=sorted((f.split('.')[-3],int(f.split('.')[-2][1:])) for f in glob.glob(L+'both.*.pkl')); n=0
for a in PG:
    d=load(*a); g=np.load(L+'pg/pg.%s.p%d.npy'%a,mmap_mode='r'); sp=d['sp']
    for q in d['marks']:
        if k3(q['kind'])!='dot' or q['kind']=='trill': continue
        s=NB.seats(q,d['ev'],sp)
        if not s: continue
        e=s[0][2]; over=s[0][1][2]; b=[int(v) for v in q['b']]
        # ink straight below/above the piece's middle: how many rows of white until ink, then does a narrow line go on 1.2-2.0 spaces further?
        cx=int(round(q['cx'])); r=range(b[3],b[3]+int(2.6*sp)) if over else range(b[1]-1,b[1]-int(2.6*sp),-1)
        col=[bool((np.array(g[y,cx-1:cx+2])<128).any()) for y in r]; white=next((i for i,v in enumerate(col) if v),99)
        if white<=1 and b[2]-b[0]<=.5*sp:
            h=his(d,e,q['kind']); n+=1
            wide=[]; 
            for y in r:
                x0=cx
                row=np.array(g[y,cx-int(1.2*sp):cx+int(1.2*sp)])<128; m=int(1.2*sp); l=m
                if not row[m-1:m+2].any(): wide.append(0); continue
                i=m
                while i>0 and row[i-1]: i-=1
                j=m
                while j<len(row)-1 and row[j+1]: j+=1
                wide.append(j-i+1)
            print(a,q['kind'][:9],b,q['sure'],'w %.2f h %.2f'%((b[2]-b[0])/sp,(b[3]-b[1])/sp),'HIS' if h else h,'| widths below, in spaces',[round(w/sp,1) for w in wide[::4]],'refused head' if any((a[0],m) in REF for z in e['heads'] for m in z['members']) else '')
print(n)
