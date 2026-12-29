import gzip,json,sys,collections
S='/private/tmp/claude-501/s/939606582134/scratchpad/'
def load(x): return json.load(gzip.open(S+'proof-run-1227/slices/%s.slice.json.gz'%x))
if __name__=='__main__':
  for x in sys.argv[1:]:
    d=load(x); g={}
    for o in d['observations']:
        n=int(o['id'].split(':')[1]); k=(o['quantity'],o['reader'], (o['value'] if False else (o.get('detail')or{}).get('owner') or '') if o['quantity']=='claimed_area' else '')
        a=g.setdefault(k,[n,n,0]); a[0]=min(a[0],n);a[1]=max(a[1],n);a[2]+=1
    print('==',x)
    for k,a in sorted(g.items(),key=lambda t:t[1][0]): print('%8d %8d %6d  %s'%(a[0],a[1],a[2],' | '.join(map(str,k))))
