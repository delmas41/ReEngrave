"""2.515 control 1: a candidate against production, tensor by tensor (2.514 tdiff_2514.py's parts).  Only model.22.cv2.* may differ,
BN statistics included.  Prints differing tensors per part and every non-cv2 tensor that differs (name, max |diff|).
    python3 tdiff.py PROD.pt CAND.pt"""
import sys, torch
def sd(p):
    ck = torch.load(p, map_location='cpu', weights_only=False)
    m = ck.get('ema') or ck['model']
    return {k: v.float() for k, v in m.state_dict().items()}
P, C = sd(sys.argv[1]), sd(sys.argv[2])
def part(k):
    if k.startswith('model.22.cv2'): return 'box part cv2'
    if k.startswith('model.22.dfl'): return 'dfl'
    if k.startswith('model.22.cv3') and k[len('model.22.cv3.0.'):].startswith('2.'): return 'class rows cv3.*.2'
    if k.startswith('model.22.cv3'): return 'class hidden cv3.*.0/1'
    return 'features 0-21'
diff, tot, bad = {}, {}, []
assert set(P) == set(C), (set(P) ^ set(C))
for k in P:
    g = part(k); tot[g] = tot.get(g, 0) + 1
    same = P[k].shape == C[k].shape and torch.equal(P[k], C[k])
    if not same:
        diff[g] = diff.get(g, 0) + 1
        if g != 'box part cv2': bad.append((k, float((P[k] - C[k]).abs().max())))
cv2d = max(float((P[k] - C[k]).abs().max()) for k in P if part(k) == 'box part cv2')
print(' | '.join('%s %d/%d differ' % (g, diff.get(g, 0), tot[g]) for g in tot), '| cv2 max |diff| %.4g' % cv2d)
print('non-cv2 tensors differing: %d' % len(bad), bad[:8])
print('CONTROL1', 'PASS' if not bad else 'FAIL')
