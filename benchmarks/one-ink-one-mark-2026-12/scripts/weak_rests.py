"""How many rest boxes the page pass found WEAK (by why) were still decided rests at ADJUDICATE (the page fact not read there)."""
import ast,collections,sys
from load import load
from census import live,D
PAGES=[('brahms-keyed/9b7f9b7e5316',1,'S'),('litolff-keyed/a273c3771687',2,'S'),('litolff-keyed/a273c3771687',3,'S')]
PAGES+=[('litolff-keyed/a1b25fbae06f',p,'F') for p in (1,4,6,8,9,10,11,16)]+[('brahms-keyed/b28c9e88c183',p,'F') for p in (0,4,5,8,12,14,19,25)]
tot=collections.Counter(); ex=collections.defaultdict(list)
for sl,pg,tag in PAGES:
    by=load(sl,[pg]); weak=[]
    for r in by.get('page/%d'%pg,[]):
        if r['quantity']=='claimed_area' and r['_t']=='o':
            d=D(r['detail'])
            if isinstance(d,dict) and d.get('owner')=='page_boxes': weak=D(d.get('rest_weak_boxes')) or []
    for cls,b,why,cell in weak:
        pre='glyph/'+cell[5:]+'/'; dec=None
        for k,rs in by.items():
            if not k.startswith(pre): continue
            gb=[x for x in rs if x['quantity']=='glyph_box']
            if not gb: continue
            bb=gb[0]['detail']['bbox_page_px']
            if all(abs(a-c)<=1.5 for a,c in zip(bb,b)) and gb[0]['detail'].get('category')=='rest':
                v=live(rs,'rest_is_not_a_rest'); dec=(v and v['value'] is False); key=k; break
        tot[(tag,sl[0],why,'decided' if dec else ('refused' if dec is False else 'nobox'))]+=1
        if dec: ex[(tag,why)].append('%s p%d %s'%(sl[0],pg,key))
for k,v in sorted(tot.items()): print(k,v)
for k,v in ex.items(): print(k,v[:12])
