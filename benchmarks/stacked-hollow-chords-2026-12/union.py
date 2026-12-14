"""the finder as reported: union of v1 (hollow lenses on a shared stem, narrow runs) and v3 (tall hollow blob beside a stem); one site per place"""
import finder as F, finder3 as F3
def v1_sites(who, p):
    out = []
    for s in F.find_page(who, p):
        n = F.narrow(s)
        if n is None: continue
        i, run = n['first'], n['run']
        hh = s['heads'][i:i + n['n_narrow']]
        iv = {1: 'second', 2: 'third', 3: 'fourth'}[n['interval']]
        out.append(dict(page=p, system=s['system'], staff=s['staff'], sp=s['sp'], kind=iv, how='lenses', n=n['n_narrow'], steps=run,
                        cx=s['cx'], cy=s['cy'], x0=min(h['cx'] for h in hh) - 12, x1=max(h['cx'] for h in hh) + 12,
                        y0=min(h['cy'] for h in hh) - 10, y1=max(h['cy'] for h in hh) + 10, sx=s['stem_x'], heads=hh, lines=s['lines']))
    return out
def v3_sites(who, p):
    out = []
    for s in F3.sites_of(F3.find_page(who, p)):
        if s['kind'] == 'fifth_or_wider': continue
        out.append(dict(page=p, system=s['system'], staff=s['staff'], sp=s['sp'], kind=s['kind'], how=s['how'], n=s['n'], steps=None,
                        cx=s['cx'] if s['how'] == 'two_sided' else s['sx'], cy=s['cy'], x0=s['x0'], x1=s['x1'], y0=s['y0'], y1=s['y1'], sx=s['sx'], heads=None, lines=s['lines']))
    return out
def merged(who, p):
    a = v1_sites(who, p); b = v3_sites(who, p); out = list(a)
    for t in b:
        dup = False
        for s in a:
            if s['system'] == t['system'] and s['staff'] == t['staff'] and abs(s['cx'] - t['cx']) <= 1.6 * s['sp'] and abs(s['cy'] - t['cy']) <= 2.5 * s['sp']:
                dup = True; break
        if not dup: out.append(t)
    return out
