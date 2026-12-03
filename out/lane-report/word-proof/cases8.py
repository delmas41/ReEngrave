import json
W = 'out/lane-report/word-proof/work/'
for pl in ('litolff','brahms'):
    o=json.load(open(W+pl+'.off.symbols.json')); n=json.load(open(W+pl+'.on.symbols.json'))
    for k in ('red_bars','bars_held_out','notes_not_written','blue_marks'):
        a,b=o[k],n[k]
        if isinstance(a,list):
            sa=set(json.dumps(x,sort_keys=True) for x in a); sb=set(json.dumps(x,sort_keys=True) for x in b)
            print(pl,k,len(a),len(b),'only off',sorted(sa-sb)[:8],'only on',sorted(sb-sa)[:8])
        else: print(pl,k,a,b)
