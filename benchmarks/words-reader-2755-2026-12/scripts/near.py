# all word / dynamic / articulation / note-mark rows in one bar (and neighbours): NAME page system staff cell
import pickle,sys,json
P='/Users/seanjohnson/Desktop/ReEngrave/library/_manager-reads-1231/probeEL/'
n=sys.argv[1]; key=[int(x) for x in sys.argv[2].split('/')]
k=pickle.load(open(P+n+'.slim.pkl','rb'))
pre='/'.join(map(str,key))
for s in ('observations','abstentions','verdicts'):
  for r in k[s]:
    d=r.get('detail') or {}
    sub=r['subject'].split('/',1)[1] if '/' in r['subject'] else ''
    hit=sub==pre or sub.startswith(pre+'/') or str(d.get('owner','')).endswith('/'+pre)
    if not hit: continue
    q=r['quantity']
    if q=='glyph_box' and not any(t in str(r.get('value')) for t in ('artic','dynamic','accid','augment')): continue
    if any(t in q for t in ('page_stroke','cell_box','staff','stroke','barline','text_c')) : continue
    if s=='observations' and q=='claimed_area' and d.get('owner') in('arc','head','stem','beam','rest'): continue
    print(s[:3],r['id'],q,r.get('reader') or r.get('decider'),r['subject'],str(r.get('value'))[:110],r.get('reason') or '',{a:(str(d[a])[:140]) for a in ('bbox_page_px','category','why','page_readings','word_there','readings','owner','place_by','how','level','candidates','kind','ink_boxes','letters') if d.get(a) is not None})
