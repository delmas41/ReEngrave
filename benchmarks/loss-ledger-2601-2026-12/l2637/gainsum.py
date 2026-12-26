"""one line per variant per publisher from gain.<tag>.txt"""
import re, collections, sys
C = collections.defaultdict(collections.Counter)
import os
for t in [x for x in ('f013', 'f0259', 'f078', 'br014') if os.path.exists('/private/tmp/claude-501/s/939606582134/scratchpad/l2637/gain.%s.txt' % x)]:
    cur = None
    for line in open('/private/tmp/claude-501/s/939606582134/scratchpad/l2637/gain.%s.txt' % t):
        m = re.match(r"\('(\w+)', '(\w+)', '(\w)'\)$", line.strip())
        if m:
            cur = m.groups(); continue
        if line.startswith('LIST'):
            cur = None; continue
        m = re.match(r'\s+(\d+)\s+(.*)', line)
        if cur and m:
            n, s = int(m.group(1)), m.group(2)
            if 'today ->' in s:
                k = s.split(' ', 1)[1].replace('today -> ', '')
                kind = s.split()[0]
                C[cur]['%s %s' % (kind, k)] += n
            elif s.startswith('nowhere'):
                if 'NOT HIS' in s:
                    C[cur]['nowhere -> WRONG plain'] += n
                elif 'written blue' in s:
                    C[cur]['nowhere -> blue'] += n
                else:
                    C[cur]['nowhere -> right plain'] += n
for k in sorted(C):
    print(k, '; '.join('%s %d' % (a, b) for a, b in sorted(C[k].items()) if 'no own curve' not in a))
