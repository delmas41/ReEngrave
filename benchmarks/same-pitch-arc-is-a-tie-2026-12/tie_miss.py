import json,re,sys
S="/private/tmp/claude-501/s/885800263654/scratchpad"
page=int(sys.argv[1]); rec=sys.argv[2]
r=json.load(open(S+"/"+rec))
k=json.load(open(S+"/sheets-p%d/key.json"%page))
pdfp=k['tiles'][0]['pdf_page_index']
bytile={(t['staff_name'],str(t['bar'])):t for t in k['tiles']}
vs=[v for v in r['verdicts'] if v['quantity']=='page_arc_binding' and v['decider']=='adjudicate_page_arc_binding' and v['subject']=='page/%d'%pdfp][0]
runs=vs['detail']['runs']
rows={o['id']:o for o in r['observations'] if o['quantity']=='page_arc'}
def sc(g):
    m=re.match(r'glyph/\d+/(\d+)/(\d+)/(\d+)/',g or '') if isinstance(g,str) else None
    return tuple(map(int,m.groups())) if m else None
mis=[l for l in open(S+"/score-off-p%d.txt"%page) if '[tie]' in l]
for l in mis:
    m=re.match(r"\s+(.*) bar (\d+)\s+\[tie\] (\S+)",l); name,bar,pitch=m.groups()
    t=bytile[(name,bar)]; me=(t['system'],t['staff'],t['cell'])
    print("== %s bar %s %s  sys/staff/cell %s"%(name,bar,pitch,me))
    for x in runs:
        ends=[sc((x.get('left') or {}).get('head')),sc((x.get('right') or {}).get('head')),sc(x.get('start')),sc(x.get('stop'))]
        wits=[sc(w) for w in x.get('witnesses',[])]
        b=(rows[x['row']]['detail']['bbox_page_px'] if x['row'] in rows else [0,0,0,0])
        hit=any(e==me for e in ends[:1]+ends[2:3]) or (ends[0] is None and any(w==me for w in wits))
        if hit or (ends[0] and ends[0][0]==me[0] and ends[0][2]==me[2] and abs(ends[0][1]-me[1])<=1):
            L=x.get('left') or {}
            print("   run",x['ordinal'],x['status'],x.get('kind'),x.get('why'),x.get('rule'),'L',L.get('head') and L['head'].split('/',2)[2] or L.get('unbound'),'| x%d-%d y%d-%d'%(b[0],b[2],b[1],b[3]),'| wit',[w.split('/',2)[2] for w in x['witnesses']][:3], x.get('unwitnessed') or '')
