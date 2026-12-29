import opt,pickle,re,json; L=opt.L
for pl,p in(('dvo',0),('dvo',2),('dvo',4),('sai',0)):
    r,t,n=opt.run(pl,p,'R','full',.5,'vis'); T=pickle.load(open(f'{L}/r3/read/T.{pl}.p{p}.pkl','rb'))['r']
    k=lambda w:re.sub(r'[^\w]','',w['t'].lower())
    a=[w for w in r if len(k(w))>=4]; b=[w for w in T if len(k(w))>=4]
    both=[w for w in a if any(k(q)==k(w) and abs(q['b'][0]-w['b'][0])<200 and abs(q['b'][1]-w['b'][1])<150 for q in b)]
    print('==',pl,p,'Apple half size',round(t,1),'s; 4+ letters: Apple',len(a),'Tesseract',len(b),'the same in both',len(both)); s=lambda x:' '.join(w['t'] for w in sorted(x,key=lambda w:(w['b'][1]//80,w['b'][0])))
    print('  BOTH:',s(both)); print('  APPLE ONLY:',s([w for w in a if w not in both])); print('  TESS ONLY:',s([w for w in b if not any(k(q)==k(w) for q in both)]))
