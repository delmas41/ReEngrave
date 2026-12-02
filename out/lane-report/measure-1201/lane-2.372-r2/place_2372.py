import sys
sys.argv = ['x']
exec(open('/Users/seanjohnson/Desktop/ReEngrave-measure-raw-1201/removed_2372.py').read().split("for run in ('out-2.372-r2', 'out-2.372-r2-tiles'):\n    for pl")[0])
for run, pre in (('out-2.372-r2-tiles', ('3', '0', '9', '5')), ('out-2.372-r2-tiles', ('10', '0', '6', '2'))):
    for arm in ('off', 'on'):
        d = parse('%s%s/work/brahms.%s.musicxml' % (R, run, arm))
        print(arm, pre, [(k, v) for k, v in d.items() if place(k) == pre])
