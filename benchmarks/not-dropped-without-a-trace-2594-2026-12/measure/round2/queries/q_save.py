import os
open(os.environ["OUTX"], "w").write(xml)
w = report.get("written") or {}
print({k: v for k, v in w.items() if "open_arc" in k}, "arcwords", xml.count("arc: tie or slur unread"), "fermatas", xml.count("<fermata"),
      "moved", len(rec.__dict__.get("_nd_fermata_on_its_mark") or ()), "barrest", rec.__dict__.get("_nd_fermata_on_the_bar_rest"), report.get("fermatas_not_written"))
