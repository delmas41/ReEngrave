import pickle,collections,numpy as np
S='/private/tmp/claude-501/s/856574397030/scratchpad/'
C,out=pickle.load(open(S+'probeEI/r1.pkl','rb'))
for pub in('litolff-fullsize','brahms'):
    X=[(C[a]['his']==C[b]['his'],d,n,o,a,b) for a,b,d,n,o in out if C[a]['pl']==pub]
    print(pub,'pairs',len(X),'same',sum(x[0] for x in X))
    for nt in (.7,.75,.8,.85,.9):
        for mg in (0,.05,.1,.15):
            f=[x for x in X if abs(x[1])<=.2 and x[2]>=nt and x[2]-x[3]>=mg]
            print(nt,mg,'called same',len(f),'truly same',sum(x[0] for x in f),end=' | ')
        print()
    bad=[x for x in X if abs(x[1])<=.2 and x[2]>=.85 and x[2]-x[3]>=.05 and not x[0]]
    for x in bad[:25]: print('  FALSE same',round(x[2],2),round(x[3],2),C[x[4]]['where'],C[x[4]]['t'],C[x[4]]['his'],C[x[4]]['our'],'|',C[x[5]]['where'],C[x[5]]['t'],C[x[5]]['his'],C[x[5]]['our'])
# lost columns and their beside prints
for i,c in enumerate(C):
    if c['his']!=c['our'] and len(c['his'])==len(c['our']):
        P=[(n,o,d,a if b==i else b) for a,b,d,n,o in out if i in(a,b)]
        print(c['pl'][:3],c['p'],c['where'],c['t'],'his',c['his'],'our',c['our'],c['items'][0]['flag'])
        for n,o,d,j in sorted(P,key=lambda z:-z[0])[:4]: print('      beside',C[j]['where'],C[j]['t'],'his',C[j]['his'],'our',C[j]['our'],'near %.2f off %.2f shift %.2f'%(n,o,d), 'TWIN' if C[j]['his']==c['his'] else '')
