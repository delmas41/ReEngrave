import json,ast,sys
S='/private/tmp/claude-501/s/939606582134/scratchpad/code-read-1221'
out=json.load(open(S+'/part3b.json'))
names=sys.argv[1:]
for n in names:
    r=out[n]
    big=[x for x in r if x[3]>5 or (x[4] and x[3]>0)]
    for (f,line,kind,lines,calls) in big[:2]:
        p='tools/omr/staged/'+f
        L=open(p).read().splitlines()
        print('###',n,f,line,kind,lines,calls[:5])
        # print the if line and ~ first 7 lines of off branch: locate 'else' region
        t=ast.parse(open(p).read())
        for nd in ast.walk(t):
            if isinstance(nd,ast.If) and nd.lineno==line:
                neg=None
                print('  IF',L[nd.lineno-1].strip()[:140])
                import importlib.util
                sys.path.insert(0,S)
                if nd.orelse: s=nd.orelse[0].lineno
                else: s=nd.end_lineno+1
                for i in range(s-1,min(s+5,len(L))): print('   ',i+1,L[i][:150])
