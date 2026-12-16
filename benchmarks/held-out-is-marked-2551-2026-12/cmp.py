"""OFF vs ON: per part the stamped notes (every note/rest written from the record carries rg=) identical in order and text;
<pitch> count; the measures that differ, by kind."""
import re, sys
def parts(x): return {m.group(1): m.group(2) for m in re.finditer(r'<part id="(P\d+)">(.*?)</part>', x, re.S)}
off, on = open(sys.argv[1]).read(), open(sys.argv[2]).read()
po, pn = parts(off), parts(on)
assert set(po) == set(pn), "part lists differ"
bad = 0
for p in po:
    a = re.findall(r'<note rg="[^"]*".*?</note>', po[p], re.S); b = re.findall(r'<note rg="[^"]*".*?</note>', pn[p], re.S)
    if a != b: bad += 1
print("parts %d, parts whose stamped notes differ %d, stamped notes %d -> %d, <pitch> %d -> %d, identical files %s" % (
    len(po), bad, len(re.findall(r'<note rg=', off)), len(re.findall(r'<note rg=', on)),
    off.count("<pitch>"), on.count("<pitch>"), off == on))
ms = lambda x: re.findall(r'<measure number="\d+">.*?</measure>', x, re.S)
wr_off = sum(len(re.findall(r'measure="yes"', b)) for b in po.values()); wr_on = sum(len(re.findall(r'measure="yes"', b)) for b in pn.values())
print("measures %d -> %d; measure=\"yes\" rests %d -> %d; 'unread' words %d -> %d" % (
    sum(len(ms(b)) for b in po.values()), sum(len(ms(b)) for b in pn.values()), wr_off, wr_on, off.count('>unread</words>'), on.count('>unread</words>')))
