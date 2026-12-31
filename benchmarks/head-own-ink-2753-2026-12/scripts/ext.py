"""EK: per saved 12-30 read, the rows the far-note reader is rebuilt from (one pickle per read)."""
import ijson,pickle,sys,time
S='/private/tmp/claude-501/s/856574397030/scratchpad/'
SETS={'lit03':[1,2,3],'lit45':[5],'lit69':[7,8,9],'bra01':[1],'bra35':[4,5],'bra78':[8],'bra1314':[14],'bra1819':[19],'bra2425':[25]}
OQ={'glyph_box','notehead_staff_position','staff_lines','staff_extent','far_head_ledger_position','cell_box','cell_staff_space','page_size','off_staff_by_own_ink','far_chord_stem_walk','notehead_staff_position_ink','notehead_ink'}
VQ={'notehead_position','pitch','notehead_is_not_a_notehead'}
n=sys.argv[1]; SETS.update(Blit4=[4],Blit6=[6],Bbra3=[3],Bbra13=[13],Bbra18=[18],Bbra24=[24],Zbra0=[0],Zbra7=[7],Zlit0=[0]); RD=dict(Blit4='lit45',Blit6='lit69',Bbra3='bra35',Bbra13='bra1314',Bbra18='bra1819',Bbra24='bra2425',Zbra0='bra01',Zbra7='bra78',Zlit0='lit03').get(n,n); P=set(SETS[n]); f=S+'l2726/reads/saved/%s.rec.json'%RD
def pg(s):
    p=s.split('/'); return int(p[1]) if len(p)>1 and p[1].isdigit() else None
o_,a_,v_=[],[],[]
for sec,Q,L in (('observations',OQ,o_),('abstentions',OQ,a_),('verdicts',VQ,v_)):
    with open(f,'rb') as h:
        for o in ijson.items(h,'record.%s.item'%sec,use_float=True):
            if o.get('quantity') in Q and pg(o.get('subject',''))in P: o.pop('basis',None); o.pop('correlated',None); L.append(o)
pickle.dump(dict(obs=o_,ab=a_,ver=v_),open('x.%s.pkl'%n,'wb')); print(n,len(o_),len(a_),len(v_))
