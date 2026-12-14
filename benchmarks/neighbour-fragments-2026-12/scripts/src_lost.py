import sys,json,re
import xml.etree.ElementTree as ET
from cell import *
R='/Users/seanjohnson/Desktop/ReEngrave/library/_shared-records/overnight-20261213-night/compare/rank/brahms.tag-all.musicxml'
root=ET.parse(R).getroot()
written=set()
for n in root.iter('note'):
    rg=n.get('rg')
    if rg and rg.startswith('glyph/1/0/'): written.add(rg)
CELLS=[(0,4),(1,1),(2,2),(2,5),(3,3),(3,4),(3,5),(5,0),(6,0),(8,0),(10,4)]
if __name__=='__main__':
  for st,ce in CELLS:
    g=cellglyphs(st,ce)
    print('== staff',st,'cell',ce)
    for k in sorted(g,key=lambda k:int(k.split('/')[-1])):
        rs=g[k]
        gb=[r for r in rs if r['quantity']=='glyph_box']
        if not gb or gb[0]['detail'].get('category')!='notehead': continue
        ver={r['quantity']:r for r in rs if r['_t']=='v'}
        nn=ver.get('notehead_is_not_a_notehead'); du=ver.get('duration')
        b=gb[0]['detail']['bbox_page_px']
        w=(k in written)
        pos=[r['value'] for r in rs if r['quantity']=='notehead_staff_position']
        dv=du['value'] if du else None
        if isinstance(dv,dict): dv='%s/%s'%(dv.get('written'),dv.get('beats'))
        print('  %3s x=%d pos=%5s %-8s %s dur=%s [%s]'%(k.split('/')[-1],b[0],'%.1f'%pos[0] if pos else '-','WRITTEN' if w else '------', 'head' if (nn and nn['value'] is False) else 'REFUSED:'+str(nn and nn['reason']),dv,du and du['reason']))
