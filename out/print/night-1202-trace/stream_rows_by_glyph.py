import ijson,sys,json,re
from ijson.common import ObjectBuilder
path,out,*ids=sys.argv[1:]
pat=re.compile('|'.join(re.escape(i)+r'(?![0-9])' for i in ids))
hits=[];n=0
cur=None;curp=None
with open(path,'rb') as f:
    for pre,ev,val in ijson.parse(f):
        if cur is None:
            if ev=='start_map' and pre.endswith('.item') and pre.count('.')<=2:
                cur=ObjectBuilder();curp=pre;cur.event(ev,val)
        else:
            cur.event(ev,val)
            if ev=='end_map' and pre==curp:
                o=cur.value;cur=None;n+=1
                s=json.dumps(o,default=str)
                if pat.search(s): hits.append({'_path':curp,'o':o})
json.dump(hits,open(out,'w'),default=str)
print(path.split('/')[-1],n,'items',len(hits),'hits',file=sys.stderr)
