import pickle,sys
res=pickle.load(open(sys.argv[1] if len(sys.argv)>1 else 'run_ns.pkl','rb'))
INST={'V.I.':'Violin','V.II.':'Violin','Viole':'Viola','Celli':'Cello','Cel.':'Cello','C.B.':'Contrabass','Ob.':'Oboe','Fag.':'Bassoon','Fl.I.':'Flute','Fl.II.':'Flute','Cl.':'Clarinet','Picc.':'Piccolo','Pic.':'Piccolo','Cor.1.2.':'Horn','Cor.3.4.':'Horn','Tr.F':'Trumpet','Tr.':'Trumpet','2.Tr.ten.':'Trombone','Tr.basso':'Trombone','Timp.Des As':'Timpani','Timp.':'Timpani'}
TRUTH={(137,0):['V.I.','V.II.','Viole','Celli','C.B.'],(140,2):['Ob.','Fag.','V.I.','V.II.','Viole','Cel.','C.B.'],(141,0):['Fl.I.','Fl.II.','Ob.','Cl.','Fag.'],(142,0):['Picc.'],
(142,1):[None]*6+['Cor.1.2.','Cor.3.4.','Tr.F','2.Tr.ten.','Tr.basso','Timp.Des As'],(143,0):['Pic.','Cl.','Cor.1.2.','Cor.3.4.','Tr.','2.Tr.ten.','Tr.basso','Timp.'],(143,1):['Pic.','Cl.'],(144,1):['Pic.']}
right=wrong=0; rows=[]
for sysk,t in TRUTH.items():
    r=res.get(('tch',sysk),{})
    for i,n in enumerate(t):
        if not n: continue
        d=r.get(i)
        if d and d['name']:
            ok=d['instrument']==INST[n]; right+=ok; wrong+=(not ok)
            rows.append((sysk,i,n,'READ-RIGHT' if ok else 'READ-WRONG',d['name'],d['instrument'],d['why'],d['dx'],d['dy']))
        else:
            rows.append((sysk,i,n,'missed',(d or {}).get('why','no word found'),(d or {}).get('surya'),(d or {}).get('tesseract'),None,None))
for x in rows: print(x)
print('READ RIGHT',right,'WRONG',wrong,'of 35')
print('--- names/refusals on staves with no printed name')
fp=0
for (nm,k),r in sorted(res.items()):
    for i,d in r.items():
        t=TRUTH.get(k) if nm=='tch' else None
        printed = t and i<len(t) and t[i]
        if not printed:
            if d['name']: fp+=1
            print(nm,k,i,'FALSE-NAME' if d['name'] else 'refused',d['why'],repr(d['surya']),repr(d['tesseract']),d['dx'],d['dy'],d['instrument'])
print('false names',fp)
