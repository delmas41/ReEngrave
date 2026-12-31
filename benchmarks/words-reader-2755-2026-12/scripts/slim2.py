import json,sys,pickle,glob,os,gc
Q=('note_mark',"letter_mold_fill","direction_word","dynamic_page_read","text_candidate","direction_text","claimed_area","page_stroke","cell_box","glyph_box","staff_lines","barline")
S='/Users/seanjohnson/Desktop/ReEngrave/library/_manager-reads-1231/probeEL/'
for f in sorted(glob.glob('/Users/seanjohnson/Desktop/ReEngrave/library/_manager-reads-1230/allon/*.on.rec.json'))+sorted(glob.glob('/Users/seanjohnson/Desktop/ReEngrave/library/_manager-reads-1231/probeEL/off-records/*.rec.json')):
    n=os.path.basename(f).split('.')[0]+('' if '.on.' in f else '.off')
    d=json.load(open(f))['record']
    from collections import Counter
    c=Counter((r['quantity'],r.get('reader')) for r in d['observations'])
    keep={}
    for s in ('observations','abstentions','verdicts'):
        keep[s]=[r for r in d[s] if r['quantity'] in Q or any(t in r['quantity'] for t in ('word','dynamic','direction','text','barline','staff','stroke','arking','note_mark','articulation','sign_before','accidental','dot','admission','echo','meter_g'))]
    pickle.dump(keep,open(S+n+'.slim.pkl','wb'))
    print(n,{k:len(v) for k,v in keep.items()}); del d; gc.collect()
