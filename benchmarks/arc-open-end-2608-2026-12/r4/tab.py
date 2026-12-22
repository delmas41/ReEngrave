import re,sys
D="/private/tmp/claude-501/s/939606582134/scratchpad/l2608r4/out"
for pp in sys.argv[1:]:
    P,PG=pp.split(":")
    c=open("%s/%s.p%s.compare.txt"%(D,P,PG)).read()
    print("== %s p%s"%(P,PG))
    for l in c.splitlines():
        s=l.strip()
        if re.match(r"(slur \(each\)|tie|pitch|value|rest|extra)\s+right->wrong",s): print("  ",s)
        if s.startswith(("UNWRITTEN->","RIGHT->","WRONG->RIGHT","UNWRITTEN->RIGHT")): print("     ",s[:260])
