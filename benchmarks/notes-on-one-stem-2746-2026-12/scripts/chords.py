import json,collections,re,glob
from tools.omr.staged import bar_truth as B
B.EDITION_OF['litolff-fullsize']='imslp575951'; B.PLATE_OF_EDITION['imslp575951']='litolff-fullsize'
W='/private/tmp/claude-501/s/856574397030/scratchpad/probeEF'; A='/private/tmp/claude-501/s/856574397030/scratchpad/l2743/arm'
READS=[('litolff-fullsize',[1,2,3],W+'/arm/litolff-fullsize.lit03'),('litolff-fullsize',[5],W+'/arm/litolff-fullsize.lit45'),
('litolff-fullsize',[9],A+'/litolff.lit139'),('brahms',[1],A+'/brahms.bra01'),('brahms',[4,5],W+'/arm/brahms.bra35'),('brahms',[14,19],A+'/brahms.bra1419')]
items={}; S={}
for pl,pg,stem in READS:
    res=B.score_file(open(stem+'.musicxml').read(),pl,pg)
    for it in res['items']:
        if it['kind'] in('pitch','value'):
            items.setdefault((pl,it['page'],it['system'],it['staff'],it['cell']),[]).append(it)
json.dump([[list(k),v] for k,v in items.items()],open(W+'/items.json','w'),default=str)
ex=next(iter(items.values()))[0]; print(ex)
L=json.load(open(W+'/led/ledger.json'))['lost']
print(L[0].keys())
