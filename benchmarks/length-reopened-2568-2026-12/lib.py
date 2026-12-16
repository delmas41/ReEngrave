import pickle, collections
S = '/private/tmp/claude-501/s/939606582134/scratchpad'
D = pickle.load(open(S + '/l2568/work/collect.pkl', 'rb'))

def chain(rows):
    """duration rows in order, the final one = not superseded"""
    sup = {r.get('supersedes') for r in rows if r.get('supersedes')}
    by = {r['id']: r for r in rows}
    finals = [r for r in rows if r['id'] not in sup]
    # order: follow supersedes back from the final
    out = []
    if not finals:
        return rows, None
    f = finals[-1]
    cur = f
    while cur is not None:
        out.append(cur)
        cur = by.get(cur.get('supersedes'))
    return list(reversed(out)), f

def one(rows):
    return rows[-1] if rows else None
