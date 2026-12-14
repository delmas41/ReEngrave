import json,sys
d=json.load(open(sys.argv[1]))
I=d['items']
idx={}
for i in I: idx.setdefault((i['page'],i['system'],i['staff'],i['cell']),[]).append(i)
T=[i for i in I if i['kind']=='tie' and i['verdict']!='right' and i['seen']=='hidden']
out=[]
for n,i in enumerate(T):
    k=(i['page'],i['system'],i['staff'],i['cell'])
    pit=[j for j in idx[k] if j['kind']=='pitch' and j['sub']==i['sub']][0]
    p=i['sub'].split()[-1]
    # stop: next cell same pitch
    nxt=None
    for c in range(i['cell']+1,i['cell']+3):
        js=[j for j in idx.get((i['page'],i['system'],i['staff'],c),[]) if j['kind']=='pitch' and j['truth']==p]
        if js: nxt=js[0];break
    out.append(dict(n=n,where=i['where'],page=i['page'],sys=i['system'],staff=i['staff'],cell=i['cell'],pitch=p,tie=i['verdict'],
      start_pitch=pit['verdict']+':'+str(pit['got']),start_flag=pit['flag'],
      stop=(nxt['verdict']+':'+str(nxt['got'])+' c%d %s'%(nxt['cell'],nxt['sub'])) if nxt else 'NEXT-SYSTEM?'))
    o=out[-1]; print(n,o['tie'],o['where'],o['pitch'],'| start',o['start_pitch'],o['start_flag'],'| stop',o['stop'])
json.dump(out,open(sys.argv[2],'w'),indent=1)
