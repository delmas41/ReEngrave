import sys
from clefseq import seq
def inforce(v):
    n = v['n']; cl = v['clefs']
    start = [None]*n; end = [None]*n; cur = None; j = 0
    byi = {}
    for (i, num, st, c, pos) in cl:
        if st != '1': continue
        byi.setdefault(i, []).append((pos, c))
    for i in range(n):
        evs = sorted(byi.get(i, []))
        s = cur
        for pos, c in evs:
            if pos == 0: s = c
            cur = c
        start[i] = s; end[i] = cur
    return start, end

if __name__ == '__main__':
  ref = seq(sys.argv[1]); our = seq(sys.argv[2])
  pairs = [p.split('=') for p in sys.argv[3].split(',')]
  for o, r in pairs:
      so, eo = inforce(our[o]); sr, er = inforce(ref[r])
      n = min(len(so), len(sr))
      bad = [i+1 for i in range(n) if (so[i], eo[i]) != (sr[i], er[i])]
      badend = [i+1 for i in range(n) if eo[i] != er[i]]
      badstart = [i+1 for i in range(n) if so[i] != sr[i]]
      print(f"{our[o]['name']}({o}) vs {ref[r]['name']}({r}): measures differ start {len(badstart)} end {len(badend)}")
      # runs
      def runs(xs):
          out=[];
          for x in xs:
              if out and x==out[-1][1]+1: out[-1][1]=x
              else: out.append([x,x])
          return out
      print('   start-diff runs:', [(a,b, so[a-1], sr[a-1]) for a,b in runs(badstart)])
