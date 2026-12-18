"""2.598 A: every detector box of one cell, from a saved mini-record (READ ONLY), with the arc_kind / rest verdicts that name it.  a_cell.py PLATE ARM PREFIX [ids...]
PREFIX e.g. glyph/11/0/1/10/  """
import json, sys
R='/Users/seanjohnson/Desktop/ReEngrave/library/_shared-records/sample-read-2593-r8-20261217/out-full-%s/work/%s.%s.mini-record.json'
plate,arm,pre=sys.argv[1:4]
r=json.load(open(R%(plate,plate,arm)))
vs={}
for v in r['verdicts']:
    if v['subject'].startswith(pre): vs.setdefault(v['subject'],[]).append(v)
rows=[o for o in r['observations'] if o['subject'].startswith(pre) and o['quantity']=='glyph_box']
rows.sort(key=lambda o:o['detail']['bbox_page_px'][0])
for o in rows:
    b=o['detail']['bbox_page_px']
    print(o['subject'].split('/')[-1].rjust(3),o['id'],o['value'][0].ljust(22),[round(x) for x in b],'w%d h%d'%(b[2]-b[0],b[3]-b[1]),'sc%.2f'%o['score'],o['reader'])
    for v in vs.get(o['subject'],[]):
        if v['quantity'] in('arc_kind','notehead_is_an_eighth_rest','unboxed_ink_is_a_rest') or (v['quantity']=='notehead_is_not_a_notehead' and v['value']):
            print('       ',v['quantity'],v['outcome'],v['value'],v['reason'])
