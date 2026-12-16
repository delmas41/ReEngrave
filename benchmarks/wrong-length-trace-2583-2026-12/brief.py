import json,sys
W='/private/tmp/claude-501/s/939606582134/scratchpad/l2583/'
p=sys.argv[1]; d=json.load(open(W+'cells_%s.json'%p))
SKIP=('claimed_by:barline','claimed_by:bracket','claimed_by:meter','claimed_by:clef','claimed_by:key','on_a_read_meter','clipped_fragment')
for k,c in d.items():
    its=c['items']
    print('==',k,its[0]['where'],' | '.join('%s%s %s t=%s g=%s%s'%(i['kind'][0],i['verdict'][0],i['sub'].replace('beat ',''),i['truth'],i['got'] or '-',' '+i['flag'] if i['flag'] else '') for i in its)[:300])
    for h in c['heads']:
        if h['cls'].startswith('flag') or h['cls'].startswith('rest'): continue
        rf=h.get('refuse'); 
        if rf and rf[2] and any(rf[1].startswith(s) for s in SKIP): continue
        if h['written'] and h.get('dur') and h['dur'][0]=='decided': continue
        dur=h.get('dur'); ds='-' if not dur else '%s/%s'%(dur[0][:4],dur[1])
        print('     %-3s %-20s x%-5d y%-5d %s %s%s'%(h['g'].split('/')[-1],h['cls'][4:22],h['x'],h['y'],ds,'W ' if h['written'] else '. ',('REF:'+rf[1]) if rf and rf[2] else ''))
