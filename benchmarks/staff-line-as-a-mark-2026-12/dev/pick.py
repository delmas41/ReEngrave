import json,sys,collections,glob
for plate in ('litolff','brahms'):
    lines=collections.defaultdict(list); bands=collections.defaultdict(list); seenpages=set()
    for d in glob.glob(f'{plate}-keyed/*/observations.jsonl'):
        for line in open(d):
            if '"staff_lines"' in line or '"page_beam_ink"' in line:
                r=json.loads(line)
                if r['quantity']=='staff_lines':
                    p=int(r['subject'].split('/')[1]); lines[p].append(r['value'])
                elif r['quantity']=='page_beam_ink' and 'bbox_page_px' in r['detail']:
                    p=int(r['subject'].split('/')[1]); bands[p].append(r['detail'])
    for p in sorted(bands):
        L=[]; seen=set()
        for v in lines[p]:
            t=tuple(v)
            if t in seen: continue
            seen.add(t); L+=v
        b=[]; seen=set()
        for d in bands[p]:
            t=tuple(d['bbox_page_px'])
            if t in seen: continue
            seen.add(t); b.append(d)
        on=sum(1 for d in b if any(d['bbox_page_px'][1]<=y<=d['bbox_page_px'][3] for y in L))
        dbl=sum(1 for d in b if d.get('levels_apart',1)>=2)
        dblon=sum(1 for d in b if d.get('levels_apart',1)>=2 and any(d['bbox_page_px'][1]<=y<=d['bbox_page_px'][3] for y in L))
        print(plate,p,'bands',len(b),'on_line',on,'levels_apart>=2',dbl,'both',dblon)
