# OFF | ON : word / dynamic / note mark / fill rows whose ink box meets a page rectangle. NAME PAGE x0 y0 x1 y1
import pickle,sys
P='/Users/seanjohnson/Desktop/ReEngrave/library/_manager-reads-1231/probeEL/'
n,pg=sys.argv[1],sys.argv[2]; X0,Y0,X1,Y1=map(float,sys.argv[3:7])
Q=('direction_word','letter_mold_fill','dynamic_page_read','note_mark','dynamic_letter','dynamic_in_a_gap')
for arm in('.off',''):
    k=pickle.load(open(P+n+arm+'.slim.pkl','rb')); print('  ---','OFF' if arm else 'ON')
    for s in('observations','abstentions'):
        for r in k[s]:
            d=r.get('detail') or {}; b=d.get('bbox_page_px')
            sp=r['subject'].split('/')
            if len(sp)<2 or sp[1]!=pg: continue
            q=r['quantity']
            if q=='claimed_area':
                if d.get('owner') not in('word','dynamic','note_mark'): continue
                b=d.get('rect') or r.get('value')
            elif q=='glyph_box':
                if not any(t in str(r.get('value')) for t in('artic','augment')): continue
            elif q not in Q: continue
            if not(isinstance(b,(list,tuple)) and len(b)==4 and all(isinstance(t,(int,float)) for t in b)): continue
            if b[0]<X1 and b[2]>X0 and b[1]<Y1 and b[3]>Y0:
                keep={a:str(d[a])[:170] for a in('why','level','kind','page_readings','readings','word_there','place_by','how','standing','source','text','R','mark','boxes_say','staff','owner') if d.get(a) not in(None,'')}
                print('  ',s[:3],r['id'][4:],q,r.get('reader'),r['subject'],repr(r.get('value'))[:60],[round(t) for t in b],r.get('reason') or '',keep)
