#!/bin/bash
cd /Users/seanjohnson/Desktop/ReEngrave/.claude/worktrees/agent-ae2cfa10eb66d0e71
T="tools/omr/tests/test_flag_default_direction.py tools/omr/tests/test_flag_docs_match_predicates.py tools/omr/tests/test_flag_single_reader.py tools/omr/tests/test_flag_triage.py tools/omr/tests/test_flags_2_306_r14.py tools/omr/tests/test_ink_rules_page.py tools/omr/tests/test_staged_capture_registry.py tools/omr/tests/test_staged_reach.py tools/omr/tests/test_staged_wiring.py tools/omr/tests/test_staged_check.py tools/omr/tests/test_staged_check_helpers.py tools/omr/tests/test_flow_map_2_331.py tools/omr/tests/test_docindex_2_647.py tools/omr/tests/test_chord_tie_pair_2_697.py tools/omr/tests/test_held_chord_ties_2_672.py"
echo "== UNSET"; env -u OMR_CHORD_TWO_TIES_READ_AS_A_PAIR python3 -m pytest $T -q -m "not slow" -p no:cacheprovider 2>&1 | grep -E "passed|failed|FAILED|ERROR|error" | head -30
echo "== ON"; OMR_CHORD_TWO_TIES_READ_AS_A_PAIR=1 python3 -m pytest $T -q -m "not slow" -p no:cacheprovider 2>&1 | grep -E "passed|failed|FAILED|ERROR|error" | head -30
echo "== check ON"; OMR_CHORD_TWO_TIES_READ_AS_A_PAIR=1 python3 -m tools.omr.staged.check 2>&1 | tail -6
echo "== check UNSET"; env -u OMR_CHORD_TWO_TIES_READ_AS_A_PAIR python3 -m tools.omr.staged.check 2>&1 | tail -3
echo "== flow_map"; python3 -m tools.omr.staged.flow_map --check 2>&1 | tail -5
echo "== docindex"; python3 -m tools.docindex --check 2>&1 | tail -5
echo REG DONE
