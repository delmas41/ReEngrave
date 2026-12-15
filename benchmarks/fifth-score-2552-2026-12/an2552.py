import sys,collections
sys.path.insert(0,'.')
from tools.omr.staged import record_io
R=sys.argv[1]
r=record_io.load_record(R)
V=r['record']['verdicts']
def show(q,n=3,filt=None):
    k=0
    for v in V:
        if v['quantity']==q and (filt is None or filt(v)):
            print(q,'|',v['subject'],'|',v.get('outcome'),'|',str(v.get('value'))[:150],'|',str(v.get('reason'))[:100]); k+=1
            if k>=n: break
if __name__=='__main__':
    for q in ('instrument','part_name','clef','key_signature','meter','movement_spans','system_staff_count','part_partition','unread_mark','slot_index','staff_ordinal','system_key','key_change'):
        show(q,3)
