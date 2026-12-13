import json, collections, sys
plate=sys.argv[1]
d=json.load(open('out/census2457/%s.census.json'%plate)); c=json.load(open('out/census2457/%s.slim.json'%plate))
cnt=collections.Counter(); rows=[]
for b in d['unread_empty']:
    k="%d/%d/%d/%d"%(b['page'],b['system'],b['staff'],b['cell']); cc=c[k]
    heads=[(o['sub'],o['val'][0]) for o in cc['obs'] if o['val'][0].startswith(('notehead','rest'))]
    fates=[(cc['fates'].get(s),cl) for s,cl in heads]
    key=tuple(sorted(set((f or 'nofate') for f,_ in fates)))
    rows.append((k,b['measure'],b.get('doubled_staff_copy'),fates))
    cnt[(len(heads)>0,key)]+=1
for kk,v in cnt.most_common(): print(v,kk)
json.dump(rows,open('out/census2457/%s.ue.json'%plate,'w'))
