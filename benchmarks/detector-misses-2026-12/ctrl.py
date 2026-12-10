import json
SCR='/private/tmp/claude-501/-Users-seanjohnson-Desktop-ReEngrave--claude-worktrees-project-status-next-steps-cfb8e2/bc10530d-1c25-4811-96cb-f6261534b141/scratchpad/'
rec=[d for d in json.load(open(SCR+'dets_record.json')) if d['src'] is None]
ca=[d for d in json.load(open(SCR+'dets_cache.json')) if d['floor']==0.25]
def iou(a,b):
    x0=max(a[0],b[0]);y0=max(a[1],b[1]);x1=min(a[2],b[2]);y1=min(a[3],b[3])
    i=max(0,x1-x0)*max(0,y1-y0); u=(a[2]-a[0])*(a[3]-a[1])+(b[2]-b[0])*(b[3]-b[1])-i
    return i/u if u else 0
hit=0;miss=[]
for r in rec:
    if any(d['cls']==r['cls'] and iou(d['rect'],r['rect'])>0.9 for d in ca): hit+=1
    else: miss.append(r)
print('record detector boxes',len(rec),'served-at-0.25 boxes',len(ca),'record boxes reproduced (same class, IoU>0.9):',hit,'not:',len(miss))
rev=sum(1 for d in ca if not any(d['cls']==r['cls'] and iou(d['rect'],r['rect'])>0.9 for r in rec))
print('served boxes not in record:',rev)
# negative control: shift the served boxes 20px, the match must collapse
sh=[dict(d,rect=[d['rect'][0]+20,d['rect'][1],d['rect'][2]+20,d['rect'][3]]) for d in ca]
print('shifted control reproduced:',sum(1 for r in rec if any(d['cls']==r['cls'] and iou(d['rect'],r['rect'])>0.9 for d in sh)))
