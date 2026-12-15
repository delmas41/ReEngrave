import json,collections
S='/private/tmp/claude-501/s/939606582134/scratchpad/w/'
it={r['id']:r for r in json.load(open(S+'stable99.json'))}
A={}
def a(ids,st,grp,why):
    for i in ids: A[i]=(st,grp,why)
# explained by place
a([1,2,3,4,5],'P','2.519/2.520','Brahms Flute 9: wind voices placer refused (a value not read), bar now red; Sean "Fix bar 9 first"')
a([6],'P','2.536','tie ends in two voices (C)')
a([10,11,12,18,40,49,50],'P','2.512','slur cases traced by place (Oboe 8, Clarinet 10, Flute 18 hairpin arm, Violin II 18, Viola 18)')
a([43],'P','2.512 slip','truth slip: one slur 18@2.5 -> 21@0 printed')
a([51,54],'P','2.524','eighth rest merged with line/beam, unboxed-rest reader reads the erased raster')
a([52,55,56,57],'P','2.532 c5 slip','Oboes 18/32: head ink centred on the top line, truth says a step higher')
a([58,82],'P','2.532 2b','far head: ledger on/edge decided wrong')
a([64],'P','2.513','fermata boxed twice, both owned (Timpani 21)')
a([65,87,88,95,96,97,98],'P','2.495','accidental never boxed / tie carry')
a([74,79,84,86],'P','2.532/2.516','stacked hollow pair, upper box high')
a([75],'P','2.516','tie across the page turn, tie_pair runs_off_the_system')
a([90,91,92,93,94],'P','2.512','chord second tie written as slur (Horns 49/50); Horns 62-64 tie chain')
a([9,28,44,45,72,73,77],'P','2.493','tie leaving the last bar of a line (2.493 counted these bars: Litolff p2 s1, Brahms p1)')
# explained by mechanism
a([62,81,99],'M','2.513','dot_role centred_and_offset_from_a_head on a low-score dot box (0.27-0.56), no dot printed')
a([80,83,85],'M','2.512','a chord\'s second tie lost (2.512 chord-tie group; #80: the pair is an old box pairing, retired per 2.536 A)')
a([71],'M','2.532 2b','far head one step off by ledger reading (Flutes 48 D6)')
# unexplained
a([14,15,16,17,19],'U','G1 two players','ADJUDICATE adjudicate_voices abstained no_voice_convention_fits; EXPORT 2.519 wind rule never tags (no two heads in one column) -> one voice')
a([22,23,24,25,26,27],'U','G1 two players','ADJUDICATE adjudicate_rest_is_not_a_rest refuses the upper player\'s eighth rests (rest_stroke_into_a_head x2, rest_outside_its_staff); EXPORT placer: fuller voice does not come to the bar; recorded split event_straddles_two_streams -> one voice')
a([20,21],'U','G1 two players','EXPORT 2.519 split not placed (fuller voice does not come to the bar); falls back to the record split, notes paired to the wrong voice')
a([30,31,32,33,34],'U','G1 two players','EXPORT divisi_from_exporter_stems split placed in time; the lower player\'s rests and tie lost, B4 moved to the lower voice')
a([7],'U','G1 two players','EXPORT: lower player\'s quarter written as an eighth in the two-voice bar (2.536 C same bar)')
a([13,39],'U','G2 other mark as dynamic/trill','GATHER: player number "1." boxed ornamentTrill (0.61, 0.72)')
a([42],'U','G2 other mark as dynamic/trill','GATHER: "1." boxed as a dynamic letter (z, 0.59); ADJUDICATE dynamic unspellable -> blue unnamed dynamic')
a([36],'U','G2 other mark as dynamic/trill','GATHER: letters of "espr." boxed dynamicF (0.55/0.49); ADJUDICATE dynamic unspellable -> blue unnamed dynamic')
a([29],'U','G2 other mark as dynamic/trill','GATHER: an eighth note\'s flag boxed dynamicF (0.43), spelled f')
a([41],'U','G2 other mark as dynamic/trill','GATHER: rehearsal letter A boxed dynamicF (0.60), spelled f')
a([47,48],'U','G3 dynamic at the barline','ADJUDICATE adjudicate_dynamic assembles letters per bar: "pp" printed across the barline -> p in bar 20, p in bar 21')
a([60,63],'U','G3 dynamic at the barline','ADJUDICATE adjudicate_dynamic: the f of "p cresc. f" printed just before the barline (it belongs to bar 19\'s first note) written in bar 18 (Bassoons: replaces his p)')
a([69,70,76],'M','2.496 (held)','GATHER: the s of sf never boxed (Flutes: letter-neighbour reading sees ink 0.13 sp left of the f); ADJUDICATE spells the lone f')
a([66,67,68],'U','G4 accidental not applied','EVALUATE accidental carry: natural printed on B3 only; truth Bn2 in the other voice/octave; carry is same-octave (CONVENTION MISSING)')
a([53],'U','G4 accidental not applied','GATHER: the natural before B4 boxed as two noteheads (F4, E5 at 0.28), written; B4 from key')
a([59],'U','G4 accidental not applied','GATHER: sharp before C4 not boxed (heads merged in a dense chord column)')
a([89],'U','G4 accidental not applied','natural on A3 (bar 56) not applied; not traced further')
a([8],'S','slip','Flute 13: a p IS printed above the Db6; truth says "no p printed"')
a([37,38],'U','other tie','Viola 11: tie decided by the old pairing (paired), not written; last eighth written a quarter (2.536 A ground)')
a([61],'U','other tie','Bassoons 23: tie_pair abstained no_stop_head')
a([35,46,78],'U','slur end','slur end one note off (Violin 8 start, Violin 18->20 end, Violin I 42 end); not traced')
assert len(A)==99, (len(A), set(it)-set(A))
json.dump({i:A[i] for i in A},open(S+'assign.json','w'))
c=collections.Counter(); h=collections.Counter(); g=collections.Counter(); gh=collections.Counter()
for i,(st,grp,why) in A.items():
    c[st]+=1; h[st]+=it[i]['hidden']
    if st in ('U','S'): g[grp]+=1; gh[grp]+=it[i]['hidden']
print(c,h); print(g); print(gh)
for i in sorted(A):
    r=it[i]; st,grp,why=A[i]
    flag=r['flag']+('/hidden' if r['hidden'] else ('' if r['flag']=='blue' else '/red bar'))
    print('| %d | %s p%d | %s | %s | %s | %s | %s | %s | %s |'%(i,r['plate'][:3],r['page'],r['where'],r['kind'],r['truth'],r['got'],flag,st,grp))
