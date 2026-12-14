import sys,json
from cell import *
import re
sys.path.insert(0,'/Users/seanjohnson/Desktop/ReEngrave/.claude/worktrees/agent-affa3363063d714b7')
tr=json.load(open('/Users/seanjohnson/Desktop/ReEngrave/.claude/worktrees/agent-affa3363063d714b7/data/hand-truth/bars/imslp317803/1.json'))['bars']
tm={(b['place']['staff'],b['place']['cell']):b for b in tr if b['place']['system']==0}
def npitch(ev):
    n=0
    for tok in ev.replace('||',' ').split():
        if tok.startswith('r/'): continue
        base=tok.split('/')[0]
        n+=len(base.split('+'))
        if '*' in tok: n+=int(tok.split('*')[1])-1
    return n
for a in sys.argv[1:]:
    st,ce=map(int,a.split(','))
    g=cellglyphs(st,ce); t=tm[(st,ce)]
    print('=== staff',st,'cell',ce,t['place']['staff_name'],'bar',t['place']['bar'],'truth pitches',npitch(t['events']))
    for k in sorted(g,key=lambda k:int(k.split('/')[-1])):
        rs=g[k]
        gb=[r for r in rs if r['quantity']=='glyph_box']
        if not gb or gb[0]['detail'].get('category') not in('notehead','rest'): continue
        b=gb[0]['detail']['bbox_page_px']
        ver={r['quantity']:r for r in rs if r['_t']=='v'}
        nn=ver.get('notehead_is_not_a_notehead')
        du=ver.get('duration')
        pos=[r['value'] for r in rs if r['quantity']=='notehead_staff_position']
        tag='HEAD' if (nn and nn['value'] is False) else ('REFUSED:'+str(nn['reason']) if nn else ('rest:'+str(ver.get('rest_is_not_a_rest',{}).get('reason'))+'/'+str(du and du['reason'])))
        print(' %3s x=%d y=%d w=%d pos=%s %s %s dur=%s'%(k.split('/')[-1],b[0],b[1],b[2]-b[0],'%.1f'%pos[0] if pos else '-',gb[0]['value'][0][:18],tag,(du['reason'] if du else None)))
