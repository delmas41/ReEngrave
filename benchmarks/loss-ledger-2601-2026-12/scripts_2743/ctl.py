import collections
exec(open('/private/tmp/claude-501/s/856574397030/scratchpad/l2743/gain.py').read().split("if __name__")[0])
cur={}
for f,pl,pg in [('bra01','brahms',[1]),('bra1419','brahms',[14,19]),('lit139','litolff-fullsize',[1,3,9])]:
    cur.update(score(P+'/l2737/rout/unset/%s.musicxml'%f,pl,pg))
if __name__=='__main__':
    for lane,_,off,on,pl,pg in arms():
        if lane.startswith(('CONTROL','2.737')) or not os.path.exists(off): continue
        x=score(off,pl,pg)
        base={k:v for k,v in cur.items() if k[0]==pl and k[2] in pg}
        d=sum(1 for k in base if x.get(k)!=base[k])
        br=sum(1 for k in base if base[k]=='right' and x.get(k)!='right'); wr=sum(1 for k in base if base[k]!='right' and x.get(k)=='right')
        print('%-34s %s %s base-differs %d (current right, arm not %d; arm right, current not %d) of %d'%(lane,pl,pg,d,br,wr,len(base)))
