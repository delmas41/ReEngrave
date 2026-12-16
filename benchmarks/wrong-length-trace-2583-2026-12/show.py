import json,sys
W='/private/tmp/claude-501/s/939606582134/scratchpad/l2583/'
p=sys.argv[1]; only=sys.argv[2:] 
d=json.load(open(W+'cells_%s.json'%p))
for k,c in d.items():
    if only and k not in only: continue
    w=c['items'][0]['where']
    print('=====',k,w,'cellbox',[round(v) for v in c['cell_box']])
    for i in c['items']: print('  ITEM',i['kind'],i['verdict'],i['sub'],'truth',i['truth'],'got',i['got'],i['flag'],i['bar_marks'][:1])
    for h in c['heads']:
        if h['cls'].startswith('flag'): print('   F',h['g'].split('/')[-1],h['cls'],h['x'],h['y']); continue
        dur=h.get('dur'); ds='-' if not dur else '%s/%s/%s'%(dur[0][:4],dur[1],(dur[2] or {}).get('beats') if dur[2] else '')
        rf=h.get('refuse'); rs='' if not rf else ('REF:'+str(rf[1]) if rf[2] else '')
        print('   %-3s %-22s x%-5d y%-5d %-5s tip%s %s %s %s'%(h['g'].split('/')[-1],h['cls'][:22],h['x'],h['y'],h.get('stem') or '',(h.get('up_tip') if h.get('stem')=='up' else h.get('down_tip')) or '', 'OUT' if h.get('tip_outside') else '', ds, ('W' if h['written'] else '.')+' '+rs))
