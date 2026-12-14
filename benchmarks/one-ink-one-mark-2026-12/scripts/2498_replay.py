import sys,os,json,pathlib,time,pickle
from tools.omr.staged import lane_report as LR
from tools.omr.staged import export as E
from tools.omr.staged.review import rerun as RR
out=pathlib.Path(sys.argv[1]); out.mkdir(parents=True,exist_ok=True)
D=pathlib.Path('/Users/seanjohnson/Desktop/ReEngrave/library/_shared-records/lane-report-slices-20261213-night/brahms-keyed/9b7f9b7e5316')
t0=time.time()
rec=LR.load_slices(D)
stored=LR._live(rec['verdicts'],('duration','rest_is_not_a_rest'))
rec['verdicts']=[]
log,_=RR.rebuild_gather(rec)
RR.run_stages(log)
result={'record':log.to_json(),'summary':log.summary()}
print('stages',round(time.time()-t0))
with LR.traced_export():
    xml,report=E.to_musicxml(result)
(out/'brahms.p01.musicxml').write_text(xml)
json.dump(report,open(out/'report.json','w'),default=str)
vs=result['record']['verdicts']
pickle.dump(vs,open(out/'verdicts.pkl','wb'))
live={k:v for k,v in LR._live(vs,('duration','rest_is_not_a_rest')).items() if LR.page_of(k[0])==1}
st={k:v for k,v in stored.items() if LR.page_of(k[0])==1}
same=[k for k,v in st.items() if k in live and LR._brief(live[k])==LR._brief(v)]
print('control: stored',len(st),'same',len(same))
print('done',round(time.time()-t0))
