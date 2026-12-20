import json,re,sys,collections
S="/private/tmp/claude-501/s/885800263654/scratchpad"
recf,page,sysi,st,c0,c1=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),int(sys.argv[4]),int(sys.argv[5]),int(sys.argv[6])
r=json.load(open(recf))
def sc(sj):
    m=re.match(r'glyph/(\d+)/(\d+)/(\d+)/(\d+)/(\d+)',sj or '')
    return tuple(map(int,m.groups())) if m else None
box={}
for o in r['observations']:
    if o['quantity']=='arc_box': box[o['subject']]=(o['value'],[int(x) for x in o['detail']['bbox_page_px']])
V=collections.defaultdict(dict)
for v in r['verdicts']:
    if v['quantity'] in('arc_kind','tie_pair','arc_is_not_an_arc'): V[v['subject']][v['quantity']]=v
for g in sorted(box,key=lambda g:(sc(g)[3],sc(g)[4])):
    s=sc(g)
    if s[0]==page and s[1]==sysi and s[2]==st and c0<=s[3]<=c1:
        ak=V[g].get('arc_kind'); tp=V[g].get('tie_pair'); nn=V[g].get('arc_is_not_an_arc')
        gr=((ak or {}).get('detail') or {}).get('grammar') or {}
        pb=gr.get('page_binding') or {}
        tr=(gr.get('tie_slur_rule') or {})
        print(g.split('/',2)[2],box[g][0],box[g][1],'NOTARC' if nn and nn['value'] else '',
              'KIND',(ak or {}).get('outcome'),(ak or {}).get('value'),(ak or {}).get('reason'),
              '| bind',pb.get('start','').replace('glyph/3/',''),'->',pb.get('stop','').replace('glyph/3/','') if pb.get('stop') else pb.get('right'),'btw',pb.get('between'),pb.get('relation'),pb.get('side'),pb.get('kind'),
              '| rule',tr.get('rule'),'stack',bool(tr.get('stack')),
              '| pair',(tp or {}).get('outcome'),(tp or {}).get('reason'))
