# cut the nine ON records to slice directories in scratch (claim_readout.cut_record's own code, other directory)
import pathlib,sys
from tools.omr.staged import claim_readout as C
C.RECORDS=pathlib.Path('/Users/seanjohnson/Desktop/ReEngrave/library/_manager-reads-1231/probeEL')
for n in sys.argv[1:]:
    print(C.cut_record(pathlib.Path('/Users/seanjohnson/Desktop/ReEngrave/library/_manager-reads-1230/allon/%s.on.rec.json'%n)),flush=True)
