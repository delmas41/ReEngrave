import json,sys,re
S="/private/tmp/claude-501/s/885800263654/scratchpad"
recf=sys.argv[1]; page=int(sys.argv[2]); sysi=int(sys.argv[3]); st=int(sys.argv[4]); c0=int(sys.argv[5]); c1=int(sys.argv[6])
r=json.load(open(recf))
rows={o['id']:o for o in r['observations'] if o['quantity']=='page_arc'}
vs=[v for v in r['verdicts'] if v['quantity']=='page_arc_binding' and v['subject']=='page/%d'%page and v['decider']=='adjudicate_page_arc_binding']
runs=vs[0]['detail']['runs']
def sh(k): return (k or '').replace('glyph/%d/'%page,'') if isinstance(k,str) else k
for x in runs:
    o=rows.get(x['row'])
    if not o: continue
    d=o['detail']
    if d.get('staff')!=[sysi,st]: continue
    xs=d['bbox_page_px']
    # cell range of witnesses
    cells=[int(w.split('/')[4]) for w in x['witnesses'] if re.match(r'glyph/\d+/\d+/\d+/\d+',w)]
    if not cells or not (c0<=min(cells) and min(cells)<=c1): continue
    L=x.get('left') or {}; R=x.get('right') or {}
    print(x['ordinal'],x['row'],'x%d-%d'%(xs[0],xs[2]),'w%.1f'%d['width_spaces'],x['status'],x.get('kind'),x.get('why'),'|',sh(x.get('start')),'->',sh(x.get('stop')),x.get('relation'),'btw',x.get('between'),x.get('rule'),
          '| L',sh(L.get('head')) if 'head' in L else L.get('unbound') or L.get('edge'),'R',sh(R.get('head')) if 'head' in R else R.get('unbound') or R.get('edge'),'| wit',[sh(w) for w in x['witnesses']][:4])
