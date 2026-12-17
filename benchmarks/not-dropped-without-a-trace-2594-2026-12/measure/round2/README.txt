2.594 round 2 (no records here). Queries run on an OFF re-adjudicated record (queries/readj.sh writes them with ../arm.py):
  zsh queries/q.sh PLATE QUERY [ENV=...]   (q.sh/tr.py load PLATE.off.readj.record.json, export it traced, exec QUERY; paths are the lane's scratch -- edit S=)
a2_*      Timpani bar 9 fix: hidden->marked by kind and newly marked bars, ON vs OFF (export-only, queries/expo.sh on2 ...)
a3_*      LilyPond of Litolff (switches ON, queries/ly.py), bars 47-53: where the red words sit
data/bind_*   every abstained page-arc binding on Litolff p2-3 / Brahms p1 (q_bind.py)
data/endu_*   every unbound end: reason, the end's point, page head width, nearest notehead box in the record (q_endu.py)
data/edge_*   each system-edge piece the join sees: partner run in the record, pieces on the other side (q_edge.py)
data/unt_*    detector arc boxes: traced by a run or not, refused or not (q_untraced.py)
data/ink_*    each dynamic word's own non-line ink width against the page's single-letter width (q_inkcount.py)
b_end_by_ink_*  the existing OMR_ARC_END_BY_INK re-adjudicated on top of the three switches, against them (queries/ink.sh)
