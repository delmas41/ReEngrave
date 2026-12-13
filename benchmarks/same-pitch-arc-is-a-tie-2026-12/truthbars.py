import json,sys
S="/private/tmp/claude-501/s/885800263654/scratchpad"
page=int(sys.argv[1]); name=sys.argv[2]; bars=sys.argv[3].split(',')
k=json.load(open(S+"/sheets-p%d/key.json"%page))
bt=json.load(open("data/hand-truth/bars/imslp984073/%d.json"%page))['bars']
tl={(t['system'],t['staff'],t['cell']):t for t in k['tiles']}
for b in bt:
    p=b['place']; t=tl[(p['system'],p['staff'],p['cell'])]
    if t['staff_name']==name and str(t['bar']) in bars:
        print('n%d bar %s cell %d TRUTH: %s | marks %s | OURS: %s'%(t['n'],t['bar'],t['cell'],b['events'],b.get('marks'),t['ours_text']))
