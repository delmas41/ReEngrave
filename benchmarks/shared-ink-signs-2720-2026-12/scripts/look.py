import pickle,geo,sheet,sys
T=[]
for a in sys.argv[2:]:
    x,s=a.split(':'); M=pickle.load(open(geo.L+f'shape.{x}.pkl','rb')); sp=M['sp']; M=M['marks']; m=M['glyph/'+s]; b=m['box']; cx,cy=(b[0]+b[2])/2,(b[1]+b[3])/2
    bx=[(n['box'],(0,0,230) if 'ccidental' in n['cls'] else (230,90,0)) for q,n in M.items() if not n['cls'].startswith('key') and abs(n['box'][0]-cx)<2.5*sp and abs(n['box'][1]-cy)<3*sp and ('ccidental' in n['cls'] or n is m)]
    T.append(sheet.tile(x,cx,cy,bx,f"{x} {s} {m['cls'][8:]} {m['verdict'][:22]}",half=3,size=440))
sheet.sheet(T,geo.L+sys.argv[1],4)
