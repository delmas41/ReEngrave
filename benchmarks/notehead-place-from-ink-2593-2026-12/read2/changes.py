import json
import os; S=os.environ.get('SCR','/private/tmp/claude-501/s/939606582134/scratchpad/read2593r3')
res=[]
import os
for plate in os.environ.get('PLATES','litolff,brahms').split(','):
    a={h['rg']:h for h in json.load(open(f'{S}/off/{plate}.off.symbols.json'))['hosts']}
    b={h['rg']:h for h in json.load(open(f'{S}/on/{plate}.on.symbols.json'))['hosts']}
    for rg in sorted(set(a)|set(b)):
        x=a.get(rg); y=b.get(rg)
        if (x and x.get('pitch'))!=(y and y.get('pitch')):
            res.append(dict(plate=plate,rg=rg,part=(x or y)['part'],measure=(x or y)['measure'],page=(x or y)['page'],
              off=x and x.get('pitch'),on=y and y.get('pitch'),offblue=x and x.get('blue'),onblue=y and y.get('blue'),box=(y or x)['box'],kind=(y or x)['kind']))
print(len(res)); 
for r in res: print(r)
json.dump(res,open(f'{S}/changes.json','w'))
