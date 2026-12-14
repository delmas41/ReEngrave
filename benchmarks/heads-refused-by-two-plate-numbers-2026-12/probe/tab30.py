import json,sys
r=json.load(open(sys.argv[1])); key=json.load(open(sys.argv[2])); lab=dict(x.split(":") for x in sys.argv[3].split(","))
hi={o['subject']:o for o in r['record']['observations'] if o['quantity']=='head_ink'}
for k in key:
    h=hi.get(k['subject']); d=h['detail'] if h else {}
    print(k['n'],lab[str(k['n'])],k['status'],k['cls'][8:],"box %.2fx%.2f"%(k['w_page_sp'],k['h_page_sp']),"ink",h['value'] if h else '-',d.get('oval_width_sp'),d.get('extent_sp'),d.get('foreign_share'))
