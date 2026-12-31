import json,sys
def load(p):
    r=json.load(open(p))['record']
    far={o['subject']:o for o in r['observations'] if o['quantity']=='far_head_ledger_position'}
    box={o['subject']:o for o in r['observations'] if o['quantity']=='glyph_box'}
    return r,far,box
a,fa,box=load(sys.argv[1]); b,fb,_=load(sys.argv[2])
xml=[open(p.replace('.rec.json','.musicxml')).read() for p in sys.argv[1:3]]
for k in sorted(fa):
    x,y=fa[k],fb[k]
    dx=x.get('detail') or {}; dy=y.get('detail') or {}
    if x.get('value')!=y.get('value') or dx.get('ledger_reason')!=dy.get('ledger_reason'):
        print(k,x.get('value'),'->',y.get('value'),'|',dx.get('ledger_reason','')[:50],'->',dy.get('ledger_reason','')[:50],'| written off/on',xml[0].count('rg="%s"'%k),xml[1].count('rg="%s"'%k), box[k]['value'] if k in box else None, (box[k].get('detail') or {}).get('bbox_page_px') if k in box else '')
for o in b['observations']:
    d=o.get('detail') or {}
    if o['quantity']=='far_head_ledger_position' and 'half_note_by_white_inside' in d: pass
import collections
for arm,r in (('off',a),('on',b)):
    rows=[o for o in r['observations'] if o['quantity']=='far_head_ledger_position']
    print(arm,'far rows',len(rows),'fell back',collections.Counter((o.get('detail') or {}).get('ink_fell_back_to_box') for o in rows),'white',sum('half_note_by_white_inside' in (o.get('detail') or {}) for o in rows))
