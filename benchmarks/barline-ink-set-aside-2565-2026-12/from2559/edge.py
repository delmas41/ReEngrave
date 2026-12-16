import json,sys,collections
d=json.load(open(sys.argv[1])); pages=sys.argv[2].split(',')
r=d['record']
cellbox={}; sp={}
for o in r['observations']:
    if o['quantity']=='cell_box': cellbox[o['subject']]=o['value']
    if o['quantity']=='cell_ink_pieces': sp[o['subject']]=o['detail'].get('staff_space_page_px')
gb={}
for o in r['observations']:
    if o['quantity']=='glyph_box': gb[o['subject']]=o
acc_v={v['subject']:v for v in r['verdicts'] if v['quantity']=='accidental'}
rows=[]
for v in r['verdicts']:
    if v['quantity']=='accidental_owner' and v['outcome']=='decided':
        s=v['subject']; p=s.split('/')[1]
        if p not in pages or int(s.split('/')[-1])>=360000: continue
        g=gb.get(s); cell='cell/'+'/'.join(s.split('/')[1:5])
        if not g or not g['value'][0].startswith('accidental'): continue
        cb=cellbox[cell]; spp=sp.get(cell) or 15.75
        bb=g['detail']['bbox_page_px']
        rows.append((round((bb[0]-cb[0])/spp,2), g['value'][0], round(g['score'],2), s, acc_v.get(v['value'],{}).get('reason')))
rows.sort()
import statistics
print('bound detector accidentals', len(rows), 'left edge from cell start (sp): <0.6:', sum(1 for r_ in rows if r_[0]<0.6), ' <1.0:', sum(1 for r_ in rows if r_[0]<1.0))
for r_ in rows[:15]: print(r_)
# printed misses: argv[3] = list of cell:x
for spec in sys.argv[3:]:
    name,cell,x=spec.split('=')
    cb=cellbox[cell]; spp=sp.get(cell) or 15.75
    print(name, 'sign left edge from cell start', round((float(x)-cb[0])/spp,2),'sp; cell x0',cb[0])
