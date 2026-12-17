import sys
exec(open('/private/tmp/claude-501/s/939606582134/scratchpad/l2586/trace.py').read().split('for tf in tfiles:')[0])
def hd(k):
    o=gb.get(k); b=o['detail']['bbox_page_px']; return ((b[0]+b[2])/2,(b[1]+b[3])/2,b)
for p,rs in runs_by_page.items():
    for r in rs:
        for side in ('left','right'):
            sd=r.get(side) or {}
            if sd.get('unbound')=='continues_in_another_curve':
                o=parows[r['row']]['detail']; sp=o['space_page_px']
                e=o['core_ends'][0 if side=='left' else 1]; e2=o['ends'][0 if side=='left' else 1]
                k=sd['candidates'][0]; cx,cy,b=hd(k)
                print(plate, r['row'], side, 'end', e2[:2], 'head', k, round(cx),round(cy), 'dx_sp %.2f dy_sp %.2f'%((cx-e2[0])/sp*(1 if side=='right' else -1),(e2[1]-cy)/sp), 'side', 'cup' if o['sagitta_spaces']>0 else 'cap')
