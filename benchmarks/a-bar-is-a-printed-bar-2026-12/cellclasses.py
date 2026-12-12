import sys, json, collections, pickle
sys.path.insert(0,'/Users/seanjohnson/Desktop/ReEngrave/.claude/worktrees/agent-ad41372bd48a5af4f')
from tools.omr.staged.judged import iter_array
from tools.omr.staged.lane_report import record_lock
R='/Users/seanjohnson/Desktop/ReEngrave/library/_shared-records/'
plate,fn=sys.argv[1],sys.argv[2]
out=collections.defaultdict(list)
mp={}
with record_lock():
    for o in iter_array(R+fn,'observations'):
        q=o.get('quantity')
        if q=='glyph_box':
            s=o['subject'].split('/')
            if len(s)>=6:
                v=o['value']
                out[(int(s[1]),int(s[2]),int(s[3]),int(s[4]))].append((v[0],o.get('detail',{}).get('bbox_page_px'),o.get('score')))
        elif q=='barline_column':
            mp[o['subject']]=o['value']
pickle.dump((dict(out),mp),open('cellclasses_%s.pkl'%plate,'wb'))
print(plate,len(out))
