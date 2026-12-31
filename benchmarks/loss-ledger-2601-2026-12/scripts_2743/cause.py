"""cause sort: verbatim classify() of l2668/cause.py (12-23); ledger-1224/cause.py is gone."""
"""OURS: sort every first-loss row of the 12-23 ledgers under a musician-level first cause; hanging rows ride with their root."""
import json,collections,re,sys
def bar_of(w):
    m=re.search(r'bar (\d+)',w); return int(m.group(1)) if m else None
def classify(r, L, second_bars):
    k,loss,st,rd,rs,how=r['kind'],r['loss'],r['stage'],r['reader'] or '',str(r['reason']),str(r['how'])
    who=r['who']
    if (r['page'],r['where']) in second_bars and k=='note': return 'C03 second: outside head written as the next note'
    if k=='slash': return 'C16 slash (lane 2.623 open)'
    if k=='clef' or 'clef_carried' in rd or 'clef_change' in rd: return 'C17 clef (lane 2.624 landing)'
    if loss in ('note one step off','note two or more steps off'): return 'C01 head placed a step or more off'
    if loss=='note: accidental only':
        if st.startswith('EXPORT'): return 'C02d accidental not carried through a tie'
        if 'apply_printed_accidental' in rd: return 'C02b sign read as another sign'
        if 'accidental_owner' in rd or 'accidental_is_not' in rd: return 'C02c sign bound to another note / left open'
        return 'C02a sign never read'
    if k=='note' and who=='his':
        if loss=='rest or value' or rs in ('beams_ambiguous','flag_ink_unread','flags_disagree') or 'stem_value' in rs: return 'C04 note length'
        if rs.startswith('claimed_by') or rs in('on_a_dynamic_letter','tremolo_slash_crosses_stem') or st.startswith('GATHER: boxed as another') or 'inside another written' in st:
            return 'C05 head not written: its ink taken by another mark'
        if loss.startswith('shifted'): return 'C09 note written at another beat'
        return 'C06 head not written: other refusal / never boxed'
    if k=='note' and who=='ours-extra':
        if 'rest' in r['sub'] or 'rest' in rs: return 'C07b extra rest written'
        return 'C07a extra note written'
    if k=='rest':
        if st.startswith('EXPORT: written at another') : return 'C08b whole-bar rest written at a later beat'
        return 'C08a rest lost or wrong'
    if k=='tie' or (r['sub'].startswith('seen arc') and r['his']=='tie') : return 'C10 tie not joined'
    if k=='slur': return 'C11 slur not joined / bound otherwise'
    if k=='dynamic':
        if r['his']=='sf': return 'C12a sf: the s not read'
        if who=='ours-extra': return 'C12c dynamic written where none is printed'
        if r['ours'] and r['ours']!=r['his']: return 'C12b dynamic letters miscounted'
        return 'C12d dynamic not read / not written'
    if k in ('staccato','accent','grace','trill','fermata'): return 'C13 '+k
    if k in ('word','rehearsal'): return 'C14 words'
    if k=='hairpin': return 'C15 hairpin'
    return 'C99 unsorted'
