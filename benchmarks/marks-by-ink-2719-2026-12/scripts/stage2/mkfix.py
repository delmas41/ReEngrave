import pickle,json,collections,numpy as np
L='/private/tmp/claude-501/s/939606582134/scratchpad/l2719/'
a=pickle.load(open(L+'fix3.pkl','rb')); MUST={(1,'lit','Bassoons','40')}
pick=[]; n=collections.Counter(); a.sort(key=lambda c:0 if (c['p'],c['pl'],c['his'][0][0],c['his'][0][1]) in MUST else 1)
for c in a:
    k=(c['kind'],c['why'] or c['sure']); lim=2 if c['kind']!='accent' or c['why'] is None else 1
    if n[(k,c['pl'])]>=lim: continue
    if c['kind']=='trill' and c['why']=='the_letters_do_not_fit' and n[(k,c['pl'])]>=1: continue
    n[(k,c['pl'])]+=1; pick.append(c)
arr,meta={}, {}
for i,c in enumerate(pick):
    nm='%s_p%d_%s_%s_%d'%(c['pl'],c['p'],c['kind'],c['why'] or 'read',i); arr[nm]=np.packbits(c['bw'],axis=1)
    m={k:c[k] for k in('kind','why','off','sure','heads','areas','arcs','dot','at') if k in c}; m['staves']=c['staves']; m['shape']=list(c['bw'].shape); m['his']=c['his']; m['place']=[c['pl'],c['p'],int(c['at'][0]+c['off'][0] if 0 else c['at'][0]),int(c['at'][1])]
    meta[nm]=m
f=lambda o:round(float(o),2)
np.savez_compressed('tools/omr/tests/data_note_marks_2719.npz',meta=json.dumps(meta,default=f),**arr)
print(len(pick),n)
