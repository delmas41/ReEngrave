import json,re,sys,collections
S="/private/tmp/claude-501/s/885800263654/scratchpad"
page=int(sys.argv[1]); recf=sys.argv[2]
r=json.load(open(recf))
key=json.load(open("%s/sheets-p%d/key.json"%(S,page)))
tiles=key['tiles']
pdfp=tiles[0]['pdf_page_index']
mis=[l for l in open("%s/score-off-p%d.txt"%(S,page)) if re.search(r"\[(tie|slur)\]",l)]
byname={}
for t in tiles: byname[(t['staff_name'],str(t['bar']))]=t
def sc(sj):
    m=re.match(r'glyph/(\d+)/(\d+)/(\d+)/(\d+)/(\d+)',sj or '')
    return tuple(map(int,m.groups())) if m else None
obs={o['id']:o for o in r['observations']}
verd=collections.defaultdict(list)
for v in r['verdicts']:
    verd[v['subject']].append(v)
cls={}
for o in r['observations']:
    if o['quantity']=='arc_box': cls[o['subject']]=(o['value'],o['detail'].get('bbox_page_px'))
sysarcs=[o for o in r['observations'] if o['quantity']=='system_arc']
places=[]
for l in mis:
    m=re.match(r"\s+(.*) bar (\d+)\s+\[(\w+)\] (.*)",l)
    name,bar,kind,what=m.groups()
    t=byname[(name,bar)]
    places.append((name,bar,kind,what,t))
done=set()
for name,bar,kind,what,t in places:
    s,st,c=t['system'],t['staff'],t['cell']
    print("== %s bar %s [%s] %s  (sys %d staff %d cell %d)"%(name,bar,kind,what,s,st,c))
    for cc in (c-1,c,c+1):
        subs=[g for g in cls if sc(g) and sc(g)[:4]==(pdfp,s,st,cc)]
        for g in sorted(subs):
            ks=[(v['quantity'],v['outcome'],str(v['value'])[:30],v['reason']) for v in verd[g] if v['quantity'] in('arc_kind','tie_pair','arc_is_not_an_arc')]
            print("   ",g,cls[g][0],"|"," ; ".join("%s:%s:%s:%s"%x for x in ks))
        for o in sysarcs:
            if sc(o['subject']) and sc(o['subject'])[:3]==(pdfp,s,st) and cc in o['detail'].get('cells',[]):
                d=o['detail']
                if o['id'] in done: continue
                done.add(o['id'])
                print("    SYSARC",o['id'],o['value'],d['pieces'],d['piece_classes'],'cells',d['cells'],'between',d.get('heads_between'),'w%.1f'%d['width_spaces'])
