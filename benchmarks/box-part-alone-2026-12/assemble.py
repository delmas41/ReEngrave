"""2.515: production's weights file with ONLY its model.22.cv2.* tensors replaced by a trained epoch's (EMA) ones.  Production is read,
never written.     python3 assemble.py PROD.pt EPOCH.pt OUT.pt"""
import sys, torch
prod, ep, out = sys.argv[1:4]
ck = torch.load(prod, map_location='cpu', weights_only=False)
key = 'ema' if ck.get('ema') is not None else 'model'
m = ck[key]; sd = m.state_dict()
e = torch.load(ep, map_location='cpu', weights_only=False); em = e.get('ema') or e['model']; esd = em.state_dict()
n = 0
for k in sd:
    if k.startswith('model.22.cv2.'):
        sd[k].copy_(esd[k].to(sd[k].dtype)); n += 1
m.load_state_dict(sd)
ck[key] = m
torch.save(ck, out)
print('assembled', out, 'from', ep, 'cv2 tensors replaced', n, 'ckpt key', key)
