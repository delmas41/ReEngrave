import json,collections,sys
exec(open('/private/tmp/claude-501/s/856574397030/scratchpad/l2743/cause.py').read())
S='/private/tmp/claude-501/s/856574397030/scratchpad/l2743'
def load():
    rows=[]
    for n in ['brahms.bra01','brahms.bra1419','litolff.lit139']:
        L=json.load(open('%s/led/%s/ledger.json'%(S,n)))['lost']
        sb=set()
        for r in L:
            if r['first_loss'] and r['who']=='ours-extra' and r['kind']=='note' and not r['sub'].startswith('beat 0 ') and 'rest' not in r['sub'] and 'noteheadHalf' in str(r['how']):
                p=r['sub'].split()[-1]
                if any(o['where']==r['where'] and o['who']=='his' and o['kind']=='note' and (o['his']==p or o['stage'].startswith('EXPORT: written at another')) and o['verdict'] in('unread','wrong') for o in L): sb.add((r['page'],r['where']))
        for r in L:
            r['read']=n
            if r['first_loss']: r['cause']=classify(r,L,sb)
            rows.append(r)
    return rows
