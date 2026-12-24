"""Re-adjudicate a saved GATHER record with this tree (rebuild_gather + run_stages), export traced, write the arm's files.
usage: tr2.py plate arm record pages outdir [flag=val ...]"""
import sys, pathlib, os, json, time
os.environ["OMR_SURYA_KEEP_ALIVE"]="0"
plate, arm, recp, pages, outd = sys.argv[1:6]
for kv in sys.argv[6:]:
    k,v=kv.split('=',1); os.environ[k]=v
from tools.omr.staged import lane_report as L
from tools.omr.staged import export as E
from tools.omr.staged.record_io import load_record
from tools.omr.staged.review import rerun as RR
from tools.omr.staged.judged import _QUANTITIES as JQ
cp=set(int(p) for p in pages.split(','))
t0=time.time()
r=load_record(recp); rec=r.get('record',r)
rec["verdicts"]=[]
log,_=RR.rebuild_gather(rec); RR.run_stages(log)
result={"record": log.to_json(), "summary": log.summary()}; del log
import pickle
pickle.dump(result, open(os.path.join(outd, "%s.%s.result.pkl"%(plate,arm)), "wb"))
obs=result["record"]["observations"]; boxes=L.glyph_boxes(obs)
glyph_obs=[o for o in obs if o.get("quantity")=="glyph_box"]
vs=result["record"]["verdicts"]
with L.traced_export():
    xml, report = E.to_musicxml(result)
sym=L.parse_symbols(xml, boxes)
sym["hosts"]=[h for h in sym["hosts"] if h["page"] is None or h["page"] in cp]
sym["loose"]=[d for d in sym["loose"] if d.get("page") is None or d["page"] in cp]
W=pathlib.Path(outd); W.mkdir(parents=True, exist_ok=True); stem="%s.%s"%(plate,arm)
(W/(stem+".musicxml")).write_text(xml)
mini={"observations": glyph_obs, "abstentions": [], "verdicts": [v for v in vs if v["quantity"] in JQ]}
mini["lean_reads"]=L.lean_reads(result["record"], cp)
(W/(stem+".mini-record.json")).write_text(json.dumps(mini, default=str))
(W/(stem+".extra.json")).write_text(json.dumps([v for v in vs if v["quantity"] in L.EXTRA_QUANTITIES], default=str))
red=report.get("bars_written_red") or {}
out=dict(plate=plate, arm=arm, hosts=sym["hosts"], loose=sym["loose"], red_bars=L._count(red.get("bars") if isinstance(red,dict) else red),
         notes_not_written=report.get("notes_not_written_total"), blue_marks=xml.count('color="%s"'%E.GUESS_COLOR))
(W/(stem+".report.json")).write_text(json.dumps(report, default=str))
(W/(stem+".symbols.json")).write_text(json.dumps(out, default=str))
print(plate, arm, 'red', out['red_bars'], 'nnw', out['notes_not_written'], 'blue', out['blue_marks'], 'sec', round(time.time()-t0))
if os.environ.get("LILY"):
    from tools.omr.staged import lilypond as LY
    import subprocess, re
    ly, lrep = LY.to_lilypond(result)
    (W/(stem+".ly")).write_text(ly)
    lyw = (lrep.get("lilypond") or lrep).get("written", {}) if isinstance(lrep, dict) else {}
    mx = report.get("counters") or {}
    proc = subprocess.run(["lilypond", "-s", "--output", str(W/(stem+"_ly")), str(W/(stem+".ly"))], capture_output=True, text=True, timeout=1800)
    info = dict(ly_returncode=proc.returncode, ly_stderr_tail=proc.stderr[-3000:], tweaks=ly.count("-\\tweak color #guessedColor ~"), tweak_slurs=ly.count("-\\tweak color #guessedColor ("),
                xml_blue_tied=xml.count('<tied color="%s"' % E.GUESS_COLOR), xml_blue_slur=xml.count('<slur color="%s"' % E.GUESS_COLOR),
                ly_found_arcs=json.dumps({k: v for k, v in json.loads(json.dumps(lrep, default=str)).items()} , default=str).count("arcs_at_a_found_head_written_blue"))
    (W/(stem+".ly.json")).write_text(json.dumps(info, default=str))
    (W/(stem+".lyreport.json")).write_text(json.dumps(lrep, default=str))
    (W/(stem+".xmlreport.json")).write_text(json.dumps(report, default=str))
    print("ly", info["ly_returncode"], "tweaks tie", info["tweaks"], "slur", info["tweak_slurs"], "xml blue tied", info["xml_blue_tied"], "slur", info["xml_blue_slur"])
