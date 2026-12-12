import json,gzip,glob,os,sys
from collections import defaultdict
R='/Users/seanjohnson/Desktop/ReEngrave/library/_shared-records/cell-maps/'
plates={'litolff':'55d95838e0709b92-dpi600','brahms':'be40c09fbd9f55f0-dpi600'}
out={}
for plate,d in plates.items():
    rows=[]
    for f in sorted(glob.glob(R+d+'/pages/*.json.gz')):
        p=json.load(gzip.open(f))
        pg=p['page_index']
        st={s['staff_index']:s for s in p['staves']}
        sp_sys=defaultdict(list)
        for s in p['staves']:
            ly=s['line_ys']
            if len(ly)>=5: sp_sys[s['system_index']].append((ly[-1]-ly[0])/4)
        bls=defaultdict(list)
        for b in p['barlines']: bls[b['system_index']].append(b['x'])
        cells=defaultdict(dict)
        for c in p['cells']:
            v=c['v']
            bb=v['bbox_page_px']['$t'] if isinstance(v['bbox_page_px'],dict) else v['bbox_page_px']
            si=v.get('system_index'); mi=v.get('measure_index'); sti=v.get('staff_index')
            cells[si].setdefault(mi,[]).append((sti,bb))
        for si in sorted(bls):
            sp=sorted(sp_sys[si])[len(sp_sys[si])//2] if sp_sys[si] else 0
            rows.append(dict(page=pg,system=si,sp=sp,barlines=sorted(bls[si]),ncells=len(cells[si]),
                cells={mi:[min(b[0] for _,b in v),max(b[2] for _,b in v)] for mi,v in sorted(cells[si].items())}))
    out[plate]=rows
json.dump(out,open('census_cells.json','w'))
for plate,rows in out.items():
    print(plate, 'pages',len({r['page'] for r in rows}),'systems',len(rows),'cells',sum(r['ncells'] for r in rows))
