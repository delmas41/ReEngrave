import json, sys
plate=sys.argv[1]
c=json.load(open('out/census2457/%s.cells.json'%plate)); slim={}
for k,v in c.items():
    slim[k]={'obs':[{'sub':o['subject'],'q':o['quantity'],'val':o['value'],'bb':(o.get('detail') or {}).get('bbox_page_px')} for o in v['obs'] if o['quantity']=='glyph_box'],
      'ver':[{'sub':x['subject'],'q':x['quantity'],'out':x['outcome'],'val':x.get('value'),'reason':x.get('reason'),'dec':x.get('decider')} for x in v['ver']],
      'fates':v['fates']}
json.dump(slim,open('out/census2457/%s.slim.json'%plate,'w'))
