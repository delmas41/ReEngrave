"""2.568 controls: notes on Sean's pages where the SECOND reader (the page beam band) was right against the stem's own count -- ON must not
make them wrong. Listed from the night record's rows (classify.pkl), checked in the arms' dur.json OFF/ON."""
import json, pickle, sys
from lib import S
from classify import truth_of, value_of
C = pickle.load(open(S + '/l2568/work/classified.pkl', 'rb'))
TP = {'litolff': (2, 3), 'brahms': (1,)}
A = S + '/l2568/arms/'
for plate, g, fate, lost, fx in C['rows']:
    if int(g.split('/')[1]) not in TP[plate]: continue
    t = truth_of(plate, g)
    if not t: continue
    for s in fx['stems']:
        w, pb = s['was'], s['pb']
        if w[0] is None or not pb or pb.get('state') != 'read': continue
        if pb.get('certain') == t['levels'] and w[0] != t['levels'] or (w[0] != w[1] and pb.get('certain') == t['levels'] and t['levels'] > 0):
            try:
                off = json.load(open(A + plate + '.off.dur.json')).get(g); on = json.load(open(A + plate + '.on.dur.json')).get(g)
            except FileNotFoundError:
                off = on = 'arm not run'
            print(plate, g, 'truth', t['q'], 'own count', w, 'band', pb.get('certain'), '| OFF', off and off['outcome'] if isinstance(off, dict) else off,
                  off and off.get('value') if isinstance(off, dict) else '', '| ON', on and on['outcome'] if isinstance(on, dict) else on, on and on.get('value') if isinstance(on, dict) else '')
            break

# the wider control: every note (any page) whose page band READ a count different from the stem's own count -- rule 1 must leave them all alone
import collections
for plate in ('litolff', 'brahms'):
    off = json.load(open(A + plate + '.off.dur.json')); on = json.load(open(A + plate + '.on.dur.json'))
    n = moved = 0; truthn = collections.Counter()
    for pl, g, fate, lost, fx in C['rows']:
        if pl != plate: continue
        if not any(s['was'][0] is not None and s['pb'] and s['pb'].get('state') == 'read' and s['pb'].get('certain') != s['was'][0] for s in fx['stems']): continue
        n += 1
        a, b = off.get(g), on.get(g)
        if a and b and (a['outcome'], json.dumps(a['value'], sort_keys=True, default=str)) != (b['outcome'], json.dumps(b['value'], sort_keys=True, default=str)):
            moved += 1; print('   MOVED', plate, g, a['outcome'], a['value'], '->', b['outcome'], b['value'])
        t = truth_of(plate, g)
        if t and a and a['outcome'] == 'decided':
            truthn['right' if abs(a['value']['beats'] - t['q']) < 1e-6 else 'wrong'] += 1
    print(plate, 'notes where the page band read a count other than the stem\'s own:', n, '| moved ON:', moved, '| of them on Sean\'s pages, decided OFF:', dict(truthn))
