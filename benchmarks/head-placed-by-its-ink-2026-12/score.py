import sys,json,pathlib,collections
sys.path.insert(0,'.')
from tools.omr.staged import bar_truth as BT
T='/private/tmp/claude-501/s/939606582134/scratchpad/p505/truth/'
R='/Users/seanjohnson/Desktop/ReEngrave/library/_shared-records/overnight-20261213-night/compare/rank/'
out={}
for plate,files in (('litolff',['imslp984073_2.json','imslp984073_3.json']),('brahms',['imslp317803_1.json'])):
    truth={}
    for f in files:
        j=json.load(open(T+f)); pl=j.get('plate') or BT.PLATE_OF_EDITION.get(f.split('_')[0])
        truth[(pl,int(j['pdf_page_index']))]=j['bars']
    print(plate,list(truth.keys()))
    res=BT.score_file(open(R+plate+'.tag-all.musicxml').read(),plate,truth=truth)
    its=[i for i in res['items'] if i['kind']=='pitch']
    print(plate,res['covered'],collections.Counter((i['page'],i['verdict']) for i in its))
    out[plate]=res['items']
json.dump(out,open('/private/tmp/claude-501/s/939606582134/scratchpad/p505/night_items.json','w'))
