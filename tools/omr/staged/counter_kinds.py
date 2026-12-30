"""ROADMAP 2.440 -- EVERY COUNTER SAYS WHAT IT COUNTS: a real loss, or bookkeeping.

The ONE registry of the export report's counters (`export.build_report` -> `current.json` `documents.<doc>.export.report`; STAGED and
LEGACY both write the same sections). A counter is named by `(section, counter)`; a scalar section is `(section, "<self>")`.

Why it exists (Sean 2026-12-12: *"2.437 - a counting error that we have seen before. How are we not already keeping track of what
is real and what isn't?"*): `dot_role_not_placed.augmentation_decided_but_unattached` misled 2.127 (1,108), 2.234 (an abstention
counted as decided) and 2.435/2.437 (1,260; ~30 real). Each finding stayed in a FINDINGS file while the counter kept its name and
its comment ("SHOULD BE RARE TO NEVER"). DECISIONS: a lane that finds a counter misleads fixes the counter itself.

THE KINDS (a kind is a claim about the counter, so it has a source):
  LOSS      the exported file lacks or misstates something the page prints. ONLY where a FINDINGS file or a print check has shown it
            (`evidence` starts `print:` or `findings:` and names the file). Never on the name alone: `test_counter_kinds` refuses it.
  ROUTE     bookkeeping: where a row went -- a duplicate, a ghost head, another staff's copy, a superseded or retired path. By its
            own definition in export.py (`evidence` `code:`) or shown (`findings:`/`print:`). A ROUTE counter is never added to a loss.
  UNSORTED  not yet shown either way. An abstention is UNSORTED, not ROUTE: it can hide a real loss (2.127: ~65 of 596 ambiguous
            dots sit beside a plain head). Read it as "look before you size a lane on it".
  COUNT     (beyond the three the lane was briefed with) a population or what the file HOLDS -- glyphs gathered, notes written, blue
            marks, balance checks. It says nothing about loss; listing 300 of them as UNSORTED would bury the 30 that are.

`says` is the plain sentence for what the counter counts. `real_part` (where a lane found the parts) says how much of it is real and
where the split is recorded -- the registry carries it so the next lane reads it with the number, not in a FINDINGS file.

A counter the registry does not know RAISES in `kind_of` and FAILS `test_counter_kinds` (control: a real new name). Wildcards are for
DECLARED families whose members are data (a mark kind, a system key, a rule name), never to quiet a missing label.
"""
from __future__ import annotations

import fnmatch
from typing import Any, Dict, Iterable, List, Optional, Tuple

LOSS, ROUTE, UNSORTED, COUNT = "LOSS", "ROUTE", "UNSORTED", "COUNT"
KINDS = (LOSS, ROUTE, UNSORTED, COUNT)
SELF = "<self>"

# section -> {"says": str, kind -> "name name ..."}.  Every counter of a section is listed under exactly one kind.
_RAW: Dict[str, Dict[str, str]] = {}


def _s(section: str, says: str, **by_kind: str) -> None:
    _RAW[section] = dict(says=says, **by_kind)


# ---------------------------------------------------------------- the gather / adjudicate census (what was read)
_s("families", "per-family funnel: glyphs gathered, decided, abstained, written (a list of rows)", COUNT=SELF)
_s("accidental_reading", "the accidental family from glyph to head (2.12x): what was gathered, owned, applied, and where each glyph went",
   COUNT="printed_glyphs_detected key_signature_glyphs_detected_and_owned_elsewhere gathered owner_decided applied heads_owned "
         "heads_contradicted unowned carried_in_bar pitches_altered_by_the_key printed_glyphs_read_into_a_verdict heads_balanced "
         "unaccounted applied_on_a_doubled_copy owners_sharing_a_head",
   ROUTE="is_a_key_signature_marker owned_by_another_staff one_ink_absorbed",
   UNSORTED="abstained_ambiguous no_candidate no_unit no_evidence refused_not_an_accidental head_belongs_to_a_nearer_staff "
            "ownership_undecided on_a_rest owner_refused")
_s("detector_views", "detector boxes by view (2.3xx): kept, found, refused", COUNT="kept_by_view_family phases_found_by_view",
   UNSORTED="refused_near_miss_by_view_class refused_with_canonical_box")
_s("stroke_ownership", "the shared ink map: every stroke claimed once (2.223)",
   COUNT="unclaimed decided merged refused_claims contested strokes unaccounted owned_by_family boxes_owning_none_of_their_ink cells")
_s("page_own_hollow_heads", "hollow heads found by their likeness to the page's own half-note heads (2.603), and the finds refused, by reason",
   COUNT="found found_likeness_min", UNSORTED="refused_by_why closest_refusals")
_s("unclaimed_classes", "detector classes no family reads (ink printed, nothing represents it)", UNSORTED="arpeggiato stringsDownBow "
   "caesura segno ottavaBracket")
_s("detected_and_unrepresented", "detected boxes no family represents (a check; should be empty)", UNSORTED=SELF)
_s("detected_and_unrepresented_total", "sum of detected_and_unrepresented", UNSORTED=SELF)
_s("decided_and_unwritten", "decided rows the file does not write (a check; should be empty)", UNSORTED=SELF)
_s("decided_and_unwritten_total", "sum of decided_and_unwritten", UNSORTED=SELF)
_s("decided_uncounted", "decided rows no family counts (a check; should be empty)", UNSORTED=SELF)
_s("abstained_without_a_family", "abstentions filed with no family (an arc kind)", UNSORTED="arc_kind")
_s("status_census", "every family's status (emitted / abstained / stub / starved) and that all are filed",
   COUNT="emitted decided_but_unwritten decided_uncounted abstained stub starved NO_QUANTITY unaccounted n_families n_filed balanced")
_s("family_refusals", "per family: boxes refused as 'not a <mark>' (a refusal is a verdict, not a loss)",
   UNSORTED="ledger_is_not_a_ledger accidental_is_not_an_accidental rest_is_not_a_rest arpeggiato_is_not_an_arpeggiato "
            "arc_is_not_an_arc dynamic_is_not_a_dynamic articulation_is_not_an_articulation flag_is_not_a_flag "
            "keysig_marker_is_not_a_marker tuplet_marker_is_not_a_marker")
_s("grand_staff_families", "families read once per grand staff", COUNT="pedal_owner ottava_owner")
_s("inferred_clefs", "clefs the INFER stage supplied (written blue)", COUNT=SELF)

# ---------------------------------------------------------------- what the file holds
_s("written", "everything the file holds, and a few tallies of how it got there (about 170 counters; see the per-name entries)",
   COUNT="""notes_before_the_hole_made_plain_by_column notes_before_the_hole_made_plain_by_two_staves notes_before_the_hole_column_agrees_own_doubt_stays
   notes_before_the_hole_blue_column_silent notes_before_the_hole_blue_column_disagrees notes_before_the_hole_blue_column_witness_is_a_guess
   notes_after_the_hole_stay_blue rests_in_a_kept_bar_stay_blue
   page_arc_runs page_arc_runs_not_witnessed page_arc_tie_pairs_replaced arc_notes_reachable_at_a_stem
   arc_across_systems_edge_pieces_in_a_part arc_across_systems_end_inside_its_run arc_across_systems_joined_by_height
   arc_across_systems_ambiguous slur_spans_across_systems arc_across_systems_two_voices arc_across_systems_no_pickup
   tied_bars_written_in_the_lower_voice tied_bar_left_its_ties_lead_into_both_voices tied_bar_left_a_tied_stem_read_up tied_bar_left_two_players_on_the_tied_beat tied_bar_notes_stem_written_as_read tied_bar_notes_stem_not_read tied_bar_notes_chord_stem_read_both_ways tie_kept_beside_another_curve open_arc_red_words_replaced_by_the_kept_tie
   slur_spans_from_page_binding slur_spans_marked tie_carries_the_accidental tie_carries_the_accidental_within_a_bar tie_links_marked tie_links_crossing_a_barline
   tie_chains_marked tie_chains_over_two_notes tie_spans_marked slur_bound_ends_in_two_voices slur_end_moved_to_its_heads_written_box
   tie_end_moved_to_its_marks_written_box tie_spans_across_systems tie_links_crossing_a_system_break arc_across_systems_edge_pieces
   page_arc_slurs_in_file page_arc_ties_in_file tacet_bars_padded bars_with_events direction_words measure_rests_read fermatas
   two_voice_bars_written_as_flag_off dynamics notes_written_in_red_bars beam_groups_from_the_one_count notes articulations
   dot_role_articulations ornaments beams beamed_events guessed_notes pitches_altered_by_the_key rests two_voice_bars_placed_in_time
   two_voice_bars_placed_past_a_cut_off_piece two_voice_cut_off_pieces_not_counted two_voice_bars_placed_over_a_guessed_length
   two_voice_forwards_written two_voice_unison_copies_kept two_voice_unison_copies_kept_rest two_voice_unison_bars_one_note_at_a_time
   two_voice_bars two_voice_bars_from_exporter_stems notes_unison_second_voice unison_copies_written unison_copy_notes_written
   accidentals_printed ties measure_rests_sized_by_the_file_meter measure_rests_sized_by_a_carried_meter guessed_rests
   measure_rests_sized_alone_in_their_voice own_voice_rest_bars_from_exporter_sum guessed_dynamics empty_bars_padded
   empty_bars_sized_by_a_carried_meter tie_starts_on_an_upper_chord_note tie_stops_on_an_upper_chord_note slurs
   two_voice_bars_written_red bars_partial bars_partial_on_a_carried_meter notes_written_in_partial_bars
   unread_gaps_written unread_gap_units two_voice_unison_copies_kept_note guessed_words two_voice_unison_copies_kept_chord_upper
   two_voice_unison_copies_kept_chord_lower two_voice_unison_bars_string rests_placed_in_the_silent_voice
   two_voice_unison_copies_kept_chord_whole notes_doubled_to_condensed_slot dot_role_articulations_on_a_doubled_copy
   solid_head_words_written held_staff_words_written
   accidentals_printed_on_a_doubled_copy bars_held_out_sum notes_held_out_sum bars_held_out_sum_on_a_doubled_staff
   bars_held_out_unread_mark notes_held_out_unread_mark bars_held_out_unread_mark_on_a_doubled_staff two_voice_bars_held_out_by_unread_mark
   bars_with_a_possible_unread_mark parts divisions wedges tuplet_notes notes_in_partial_gaps
   arc_across_systems_other_kind_span_replaced fermatas_duplicated_across_voices voices_placed_by_x_bars slash_tremolos
   slash_tremolos_on_a_doubled_copy string_chord_notes_reprinted""",
   ROUTE="page_arc_boxes_replaced old_tie_pairing_retired page_arc_boxes_shared_with_an_unwritten_run_kept "
         "tie_arcs_naming_an_already_named_pair slur_bound_same_two_notes_as_another_reading arc_across_systems_end_already_spanned",
   LOSS="bars_written_red",
   UNSORTED="""page_arc_runs_abstained page_arc_runs_kind_unread_nothing_written tie_pitch_contradiction_one_end_unsure
   page_arc_slurs_not_in_file page_arc_ties_not_in_file arc_kind_unread_marked slur_from_unread_note_marked arc_from_unread_note_marked
   arc_to_unread_note_marked slur_to_unread_note_marked tie_to_unread_note_marked tie_from_unread_note_marked slur_both_ends_unwritten
   tacet_bars_not_padded_without_meter tacet_spans_declined_unidentified_part bars_with_events_without_a_meter
   bars_judged_by_a_carried_meter two_stems_bars_declined empty_bars_padded_without_meter unread_bar_marks_written
   dropped_head_spots_marked two_voice_bars_not_placed_a_glyph_of_the_bar_was_not_written claimed_gap_events_kept_blue
   notes_after_a_guessed_note_in_an_unjudged_bar
   arcs_marked_for_an_unread_note two_voice_bars_refused_a_stream_has_no_written_note unread_mates_marked
   two_voice_bars_refused_event_straddles_two_streams two_voice_bars_not_placed_the_fuller_voice_does_not_come_to_the_bar
   two_voice_bars_not_placed_a_value_was_not_read two_voice_bars_over_a_guessed_length_left_a_players_line_comes_out_short
   two_voice_bars_over_a_guessed_length_left_its_copy_would_be_written_plain tie_carry_undone_not_written tie_carry_within_a_bar_undone_not_written bars_marked_clef_unread bars_marked_key_unread
   rests_duplicated_across_voices voices_placed_by_x_refused two_voice_bars_refused_a_stream_is_another_staffs_heads""")
_s("guessed", "blue marks (GUESSED): the file carries them flagged; a guess may still be wrong", COUNT="notes rests dynamics total by_rule")
_s("guess_guard_hits", "where a later step met a note already carrying a guess (2.412)", COUNT="hits log")
_s("part_join", "which staff is which part, and what was relocated, reinstated or doubled at export",
   COUNT="unidentified_parts held_out_staves relocated_at_export unboxed_rests_placed divisi_at_export refusals_reinstated "
         "marks_census join_decided join_used join_reason systems staves_per_system parts fragmented slots stranded condensed_doubling slash_tremolos")
_s("slash_tremolo_balance", "tremolo slashes (2.458): bound to a note's stem -> written, held in a bar, or counted unwritten (a ledger split, not a loss count)",
   COUNT="bound attached written held_in_a_bar balanced", UNSORTED="head_not_written same_head_as_another_stem")
_s("marks_census", "marks by family: read, written, and where the rest went", COUNT="notehead accidental rest")
_s("measure_numbering", "bar numbers the file carries", COUNT="systems document_bars scheme endings printed_bar_check")
_s("tacet_padding", "silent bars padded so parts line up", COUNT="tacet_bar_total parts_tacet_somewhere bars_padded balanced spans",
   UNSORTED="bars_not_padded_without_meter bars_not_padded_without_a_number")

# ---------------------------------------------------------------- notes and rests
_s("notes_not_written", "reasons a note or rest box did not reach the file, ONE count per reason: refusals, duplicates, another "
   "staff's copy and real misses are all in here together (2.427: 'a label, not a loss'; 2.435: 'refusal names are not causes')",
   ROUTE="""not_a_notehead:notehead_is_a_duplicate_box not_a_rest:rest_is_a_duplicate_box not_a_notehead:stacked_head_duplicate
   mark_group_duplicate not_a_notehead:is_a_rest_twin not_a_notehead:too_narrow not_a_notehead:stem_end_ink_unladdered""",
   UNSORTED="""owned_by_another_staff not_a_rest:claimed_by:page_claim not_a_notehead:claimed_by:word not_a_rest:claimed_by:barline
   not_a_notehead:claimed_by:whole_rest not_a_notehead:claimed_by:key_signature not_a_notehead:claimed_by:leading_column
   not_a_notehead:claimed_by:meter not_a_notehead:clipped_fragment not_a_notehead:claimed_by:barline not_a_rest:rest_has_a_stem
   duration_narrowed not_a_notehead:claimed_by:rest not_a_rest:rest_is_an_accidentals_ink not_a_notehead:on_a_dynamic_letter
   not_a_rest:rest_clipped_by_crop not_a_rest:rest_outside_its_staff not_a_notehead:is_a_beam_piece not_a_notehead:is_the_beam_at_a_stems_end not_a_notehead:is_the_flag_at_a_stems_end not_a_notehead:less_than_half_a_heads_ink not_a_notehead:is_a_blot_at_a_stems_end not_a_notehead:claimed_by:accidental
   not_a_notehead:claimed_by:page_claim unread:wide_box_unread not_a_rest:rest_on_a_dynamic_letter not_a_notehead:belongs_to_a_nearer_staff
   not_a_notehead:claimed_by:clef not_a_notehead:taller_than_a_head relocation_not_a_head_by_ink not_a_notehead:claimed_by:beam
   not_a_notehead:claimed_by:bracket not_a_notehead:tremolo_slash_crosses_stem not_a_notehead:is_an_arc_tail rest_duration_abstained
   rest_duration_narrowed not_a_notehead:claimed_by:dynamic relocation_inside_owner_view not_a_notehead:head_cut_piece
   not_a_rest:rest_stroke_into_a_head relocation_on_another_mark not_a_notehead:stem_end_ink_disagrees not_a_notehead:wider_than_a_head cell_past_the_last_bar
   not_a_rest:rest_overlaps_a_notehead not_a_notehead:is_a_rest_shape not_a_notehead:stem_end_ink_claimed
   not_a_rest:rest_touches_two_staff_lines not_a_notehead:claimed_by:articulation not_a_rest:rest_is_a_slashed_stem duration_abstained
   ink_is_a_whole_rest chord_value_undecided not_a_notehead:on_a_read_meter not_a_notehead:claimed_by:dot
   not_a_notehead:taller_than_a_filled_head ink_not_head_shaped unread:taller_than_one_rest not_a_notehead:is_a_dot
   not_a_rest:claimed_by:key_signature not_a_rest:claimed_by:bracket not_a_notehead:on_a_barline unread:taller_than_one_head owner_not_read
   relocation_value_disagrees_with_its_chord""")
_s("notes_not_written_total", "the SUM of notes_not_written: a mixture of ROUTE and unsorted reasons, never a count of lost notes "
   "(2.435: ~82 Litolff / ~177 Brahms 'candidate lost' boxes are not notes on the print)", UNSORTED=SELF)
_s("notes_not_written_by_system", "notes_not_written split by system (key '<system>/<staff>'; the keys are a declared wildcard family below)")
_s("balance", "events in the log -> events written + not written (the exporter's own conservation line)",
   COUNT="events_in_log unboxed_rests_placed noteheads_in_log rests_in_log events_written notes_doubled_to_condensed_slot "
         "notes_unison_second_voice relocated_heads_written balanced",
   ROUTE="rests_duplicated_across_voices", UNSORTED="events_not_written")
_s("conservation", "read by ADJUDICATE -> written + not written, with the bars they sit in",
   COUNT="read_by_adjudicate written written_guessed in_red_bars in_partial_gaps in_held_bars located", UNSORTED="not_written not_written_total")

# ---------------------------------------------------------------- unread bars (marked, never invented)
_s("partial_bars", "bars written with an unread gap (PARTIAL_BARS): the read part kept, the gap marked",
   COUNT="mode written written_on_a_carried_meter rows_written_in_partial_bars rows_in_gaps planned_bars planned_rows_written "
         "planned_rows_in_gap planned_on_a_carried_meter bars",
   UNSORTED="unread_gaps stay_held_by_reason")
_s("dropped_head_marks", "spots marked where a head was dropped", COUNT="flag mode filed bars bars_marked spots_marked list")
_s("bars_written_red", "bars written red: the durations do not add up, a cleanup action each (2.435 sampled what makes a bar red)",
   COUNT="flag color noteheads_and_rests read guessed two_voice bars_list", LOSS="bars")
_s("red_bar_reasons", "every unread / red / partial bar with the reason it was FIRST lost (2.464; a counter over the three bar lists, writes nothing)",
   COUNT="unread red partial")
_s("possibly_unread_mark", "bars with a possible unread mark", UNSORTED="bars holds_out of_bars_with_events marked")
_s("bars_held_out_sum", "bars held out because the bar sum fails", UNSORTED="bars bars_on_a_doubled_staff of_bars_with_events "
   "bars_with_events_without_a_meter bars_judged_by_a_carried_meter fraction noteheads_and_rests held held_doubled_staff_copies")
_s("bars_held_out_unread_mark", "bars held out because of an unread mark", UNSORTED="bars bars_on_a_doubled_staff of_bars_with_events "
   "fraction noteheads_and_rests held")
_s("unread_empty_bars", "bars the file prints as UNREAD (red, nothing invented)", LOSS="bars", COUNT="list")
_s("unread_bar_marks", "the unread-bar marks written; `unread` repeats unread_empty_bars.bars", COUNT="words color unread "
   "held_out_sum held_out_unread_mark partial written")
_s("meter_returns_not_read", "meter returns the file did not read", UNSORTED=SELF)
_s("meters_not_read", "meters the file did not read", UNSORTED=SELF)

# ---------------------------------------------------------------- arcs
_s("arcs_not_written", "reasons an arc box did not reach the file, ONE count per reason: refusals, boxes a page arc REPLACED, boxes an old "
   "path RETIRED and real misses are in here together (2.316/2.360 split them for the ranking)",
   ROUTE="replaced_by_page_arc old_box_path_retired tie_pair_enters_from_previous_system tie_pair_no_start_head tie_pair_no_head_near_the_arc "
         "tie_pair_no_stop_head tie_pair_no_pair_at_one_position tie_pair_runs_off_the_system tie_pair_not_adjacent tie_pair_spans_a_whole_bar "
         "tie_pair_narrowed",
   UNSORTED="""not_an_arc:ink_is_a_staff_line kind_arc_ends_unread not_an_arc:claimed_by:key_signature kind_same_pitch_accidental_unread
   kind_stack_slur_over_two_same_pitch_notes tie_pitch_contradiction tie_ends_in_two_voices slur_bound_end_not_in_file tie_end_not_in_file
   arc_ends_in_one_chord kind_same_pitch_awaits_sounding tie_spelling_differs""")
_s("tie_pairing", "the old tie pairing record (a string)", COUNT=SELF)
_s("tie_contradictions", "ties whose two ends disagree in pitch (a list)", UNSORTED=SELF)
_s("tie_links", "every tie link written (a list)", COUNT=SELF)
_s("arcs_not_written_total", "the SUM of arcs_not_written: includes every replaced and retired box", UNSORTED=SELF)

# ---------------------------------------------------------------- articulations, dots, ornaments, wedges, words, fermatas
_s("articulations_not_written", "reasons an articulation did not reach the file",
   ROUTE="artic_duplicate_of_twin artic_lost_to_twin",
   UNSORTED="not_an_articulation:ledger_between_staff_and_note artic_no_notehead artic_heads_about_equally_near "
            "not_an_articulation:claimed_by:page_claim artic_owning_notehead_not_written artic_owned_by_another_staff "
            "artic_stem_direction_unread artic_stem_contradicts_class_side not_an_articulation:claimed_by:earlier_mark")
_s("articulations_not_written_total", "sum of articulations_not_written", UNSORTED=SELF)
_s("articulation_balance", "articulation marks in the log -> written + not written", COUNT="marks_in_log written balanced",
   UNSORTED="not_written")
_s("dot_role_not_placed", "dots (augmentation and staccato) the file did not place, by the fate of the dot's ROLE verdict",
   ROUTE="augmentation_decided_but_unattached augmentation_same_dot_carried_by_its_other_box",
   UNSORTED="augmentation_head_not_written augmentation_note_already_dotted augmentation_unattached abstained_ink_owned_by_another_mark abstained_dot_role_ambiguous abstained_on_a_barline abstained_on_a_stroke "
            "staccato_owning_notehead_not_written abstained_no_notehead_or_rest_in_cell abstained_wedge_points_away "
            "abstained_wedge_without_a_head bar_does_not_add_up")
_s("dot_role_not_placed_total", "sum of dot_role_not_placed: includes augmentation_decided_but_unattached, so it is NOT a count of "
   "dots the file lost", UNSORTED=SELF)
_s("dot_role_balance", "every augmentation/staccato dot -> attached or written, or not placed",
   COUNT="population attached_augmentation written_staccato written_staccato_on_a_doubled_copy attached_staccato_before_hold_out "
         "attached_staccatissimo_before_hold_out balanced", UNSORTED="not_placed")
_s("ornaments_not_written", "reasons an ornament did not reach the file", UNSORTED="ornament_no_notehead ornament_owning_notehead_not_written")
_s("ornaments_not_written_total", "sum of ornaments_not_written", UNSORTED=SELF)
_s("ornament_balance", "ornament marks in the log -> written + not written", COUNT="marks_in_log written balanced", UNSORTED="not_written")
_s("wedges_not_written", "reasons a wedge did not reach the file", UNSORTED="wedge_anchor_note_not_written wedge_neither_anchor_written")
_s("wedges_not_written_total", "sum of wedges_not_written", UNSORTED=SELF)
_s("wedges_unbound", "wedges written without a bound start or stop (the hairpin is in the file)",
   UNSORTED="no_page_frame tip_unbound inside_a_word one_note_wedge")
_s("wedge_balance", "wedge rows in the log -> written + not written", COUNT="rows_in_log decided abstained written balanced",
   UNSORTED="not_written")
_s("direction_words_not_written", "direction words that did not reach the file; a NEGATIVE entry is a count the exporter nets, not a "
   "loss (Litolff placed_but_not_rendered -28)", UNSORTED="cell_not_in_any_part placed_but_not_rendered")
_s("direction_words_not_written_total", "sum of direction_words_not_written (can be negative)", UNSORTED=SELF)
_s("direction_words_held_back", "direction words the exporter held back", UNSORTED="total by_reason")
_s("direction_balance", "direction words decided -> placed -> written", COUNT="words_decided placed written balanced",
   UNSORTED="not_written")
_s("fermatas_not_written", "fermatas that did not reach the file", UNSORTED="fermata_no_carrier fermata_owning_glyph_not_written")
_s("fermatas_not_written_total", "sum of fermatas_not_written", UNSORTED=SELF)
_s("fermata_balance", "fermata marks in the log -> written, duplicated, absorbed, not written",
   COUNT="marks_in_log written balanced", ROUTE="duplicated_across_voices absorbed_by_a_shared_event", UNSORTED="not_written")

# ---------------------------------------------------------------- declared wildcard families (members are data, not names to label)
# (section, pattern, kind, says, evidence)
WILDCARDS: List[Tuple[str, str, str, str, str]] = [
    ("written", "guessed_by_rule:*", COUNT, "blue marks written by one INFER/guess rule (the rule name is the key)", "code: export.py guessed.by_rule"),
    ("notes_not_written", "not_a_notehead:claimed_by:*", UNSORTED, "a box refused as a note because another mark's ink owns it "
     "(2.427: a label from a later decider, not a loss)", "findings: lane-2.427 benchmarks/beams-on-the-page-2026-12/FINDINGS.md"),
    ("notes_not_written", "not_a_rest:claimed_by:*", UNSORTED, "a box refused as a rest because another mark's ink owns it", "findings: same"),
    ("arcs_not_written", "not_an_arc:claimed_by:*", UNSORTED, "a box refused as an arc because another mark's ink owns it", "findings: same"),
    ("articulations_not_written", "not_an_articulation:claimed_by:*", UNSORTED, "a box refused as an articulation, another mark owns it", "findings: same"),
    ("notes_not_written_by_system", "*/*", UNSORTED, "notes_not_written for one system/staff (keys are '<system>/<staff>')", "code: export.py"),
    ("unclaimed_classes", "*", UNSORTED, "a detector class no family reads (the class name is the key)", "code: export.py"),
]

# ---------------------------------------------------------------- what the counters REALLY count: the lanes' decompositions
# (section, counter) -> (evidence, real_part). `real_part` is the measured split, quoted from the FINDINGS file named in `evidence`.
NOTES: Dict[Tuple[str, str], Tuple[str, str]] = {
    ("dot_role_not_placed", "augmentation_decided_but_unattached"): (
        "findings: benchmarks/omr-aug-dots-2026-10/FINDINGS.md (2.127); lane-2.437 benchmarks/value-marks-joined-2026-12/FINDINGS.md",
        "LEDGER, not the file. 2.127 (Brahms 1,108): 555 name a ghost head another staff owns (the real head carries the dot in 385), 377 are "
        "the SAME dot a head already carries from its own cell, 149 name a head whose duration is narrowed, 16 real-or-flag-curl, 11 other. "
        "2.437 (Brahms 1,260): 635 foreign ghost heads whose real head IS dotted, 547 heads another staff owns (533 of those owners dotted), "
        "38 duplicate/superseded rows; ~30 real. Third time it misled a lane (2.127, 2.234, 2.435). Size dotted notes from the written file. "
        "2.452 (main 231fb5892, Brahms 1,260 reproduced): SPLIT by the export into the four names below; a 40-row seeded print look found 0 of 40 "
        "a dotted note written plain (38 the other box of a dot whose note IS dotted, 1 dot carried by another row, 1 a flag tip)."),
    ("dot_role_not_placed", "augmentation_same_dot_carried_by_its_other_box"): (
        "print: lane-2.452 (ours, 40 seeded Brahms rows, crops out/print/2452/seed40)",
        "The same printed dot (one page mark, or one stroke of the cell) is attached through its other box: NOT a loss. Brahms 1,184 of 1,260."),
    ("dot_role_not_placed", "augmentation_note_already_dotted"): (
        "print: lane-2.452 (ours)", "The note this dot names is written dotted through another dot row: NOT a loss. Brahms ~25."),
    ("dot_role_not_placed", "augmentation_head_not_written"): (
        "print: lane-2.452 (ours, Brahms p0-8)", "The note the dot names was not written (a ghost copy another staff owns, or a head the file lost): a head question "
        "first; a dot loss only where the written note beside the dot is plain. Brahms 35."),
    ("dot_role_not_placed", "augmentation_unattached"): (
        "print: lane-2.452 (ours, Brahms p0-8: 9 rows)", "Nothing carries it: p0-8 5 of 9 an eighth's flag tip (file right), 1 inside a rest, 2 real dots whose "
        "note is written dotted, 1 pair whose head is not written. Brahms ~16."),
    ("dot_role_not_placed", "abstained_dot_role_ambiguous"): (
        "findings: benchmarks/omr-aug-dots-2026-10/FINDINGS.md; benchmarks/acceptance/FINDINGS.md ranking row 5 (2.234)",
        "An abstention, not a decision (2.234 counted it as decided). 2.127: of 596 Brahms dots ~65 sit beside a decided-plain head (the real "
        "loss); most of the rest are not dots (speck, f/ff letter tip, slur end, ledger piece). Ranking row 5 subtracts the specks (2.265)."),
    ("dot_role_not_placed_total", SELF): ("findings: same", "contains augmentation_decided_but_unattached (a ledger count, ~30 real of 1,260): not a loss count."),
    ("notes_not_written", "not_a_notehead:too_narrow"): (
        "print: lane-2.435 benchmarks/scoreboard-2026-12/FINDINGS.md (Brahms 19/20); benchmarks/acceptance/overnight/ranking/rank_table.py APART_TOO_NARROW (0 real of 24)",
        "Mostly NOT a note: 19 of 20 sampled Brahms boxes are not notes on the print (readers were models, not Sean)."),
    ("notes_not_written", "not_a_notehead:stem_end_ink_unladdered"): (
        "print: lane-2.435 benchmarks/scoreboard-2026-12/FINDINGS.md (Brahms 14/15)", "Mostly NOT a note: 14 of 15 sampled are not notes on the print."),
    ("notes_not_written", "owned_by_another_staff"): (
        "findings: benchmarks/omr-aug-dots-2026-10/FINDINGS.md section 1 (for DOTS); not measured for notes",
        "A ghost head another staff owns (the real head elsewhere is written): ROUTE for the dots that name it (2.127), UNSORTED for notes -- "
        "not yet shown on the print."),
    ("notes_not_written_total", SELF): (
        "print: lane-2.435 benchmarks/scoreboard-2026-12/FINDINGS.md",
        "A SUM of reasons; ~82 Litolff / ~177 Brahms of the 'candidate lost' boxes are not notes on the print, so the headline "
        "'printed notes written' undercounts what we write of real notes. Never read it as lost notes."),
    ("arcs_not_written", "replaced_by_page_arc"): ("code: export.py `page_arc_boxes_replaced`", "the page arc IS written; the old box was replaced. Not a lost arc."),
    ("arcs_not_written", "old_box_path_retired"): ("code: export.py", "the old box path writes nothing since 2.305; not a lost arc (2.360)."),
    ("arcs_not_written_total", SELF): ("findings: rank_table.py 2.316/2.360", "includes every replaced and retired box: use counted_marks' arcs row, not this."),
    ("bars_written_red", "bars"): (
        "print: lane-2.435 benchmarks/scoreboard-2026-12/FINDINGS.md 'What makes a bar red' (sample-weighted: Litolff 219 of 237, Brahms ~285 of 305 classed as a wrong value, missing note/rest, extra rest/note or two voices strung)",
        "Each red bar is a bar with a real error on the print by that sample (readers were models, not Sean). It is marked red, so the file says so."),
    ("written", "bars_written_red"): ("print: same as bars_written_red.bars", "the same count as bars_written_red.bars (a repeat, not a second witness)."),
    ("unread_empty_bars", "bars"): (
        "print: lane-2.435 benchmarks/scoreboard-2026-12/FINDINGS.md (Litolff 40/40 sampled were hollow half notes, real music); rank_table.py row 3",
        "Real printed music the file does not hold (marked unread). Brahms: two of the unread bars (m40, m216) are not bars (a repeat barline; a key-change slot)."),
    ("balance", "rests_duplicated_across_voices"): (
        "code: export.py `_rests_to_the_silent_voice` (netted out of the balance)",
        "A rest the exporter copies into a second voice on purpose and nets out of events_written. ROUTE in the balance; 2.435 found a rest "
        "copied into a PHANTOM voice at onset 0 is a real extra-rest error (14/16 Brahms mixed bars) -- that is a different count (2.439)."),
    ("written", "rests_duplicated_across_voices"): (
        "findings: lane-2.435 benchmarks/scoreboard-2026-12/FINDINGS.md (theme 3)",
        "UNSORTED, not ROUTE: it counts rests copied across voices, and a copy into a phantom voice is a real extra rest on the print (~47 Brahms bars)."),
    ("notes_not_written", "duration_narrowed"): (
        "findings: lane-2.427 benchmarks/beams-on-the-page-2026-12/FINDINGS.md",
        "The verdict reason `beams_ambiguous` fills this bucket: ~three quarters of it is not notes (clef, letter, slash boxes the duration decider ran on); of the real "
        "ones a quarter are real heads. A label from the deciding verdict's REASON, not a population of the thing the reason names."),
}

# the evidence a ROUTE counter without its own NOTES entry rests on (a ROUTE claim needs a source too, never the bare name)
_ROUTE_EVIDENCE: Dict[str, str] = {
    "accidental_reading": "code: export.py -- the glyph belongs to the key reader, another staff, or another mark's ink (by definition; not print-checked)",
    "written": "code: export.py -- a box a page arc REPLACED, a path RETIRED, or a row counted twice (by definition; not print-checked)",
    "notes_not_written": "code: export.py -- the reason names a duplicate/twin box of a note or rest that is written, or (too_narrow, stem_end_ink_unladdered) print: lane-2.435",
    "arcs_not_written": "findings: benchmarks/acceptance/overnight/ranking/rank_table.py APART_PAIRING (2.360): the OLD tie pairing writes nothing since 2.305; ~9 real arcs of 96 sampled",
    "articulations_not_written": "code: export.py -- the mark is a duplicate of / lost to a twin box that is written",
    "balance": "code: export.py -- netted out of events_written by the balance itself",
    "fermata_balance": "code: export.py -- a fermata copied to a voice / absorbed by a shared event is counted once in the file",
    "dot_role_not_placed": "findings: omr-aug-dots-2026-10 + lane-2.437 (see NOTES)",
}

# verdict REASONS that are not export counters but have misled lanes (read in `claim_readout`/`regather_report` funnels, never in the report)
REASON_NOTES: Dict[str, Tuple[str, str]] = {
    "beams_ambiguous": ("findings: lane-2.427 benchmarks/beams-on-the-page-2026-12/FINDINGS.md",
                        "a duration verdict filed for ANY box that reaches the duration decider (clef, letter, slash included): of the 125 boxes sampled, 69 were already refused as "
                        "notes (a label, not a loss); of the rest ~20 are not notes; over four pages about a quarter are real notes, a third of those unbeamed quarters."),
    "augmentation_decided_but_unattached": ("findings: omr-aug-dots-2026-10 + lane-2.437; print: lane-2.452",
                                            "a ledger count; 0 of 40 seeded Brahms rows a dotted note written plain (2.452 split it into four names; see NOTES)."),
    "too_narrow": ("findings: lane-2.435", "19/20 Brahms sampled are not notes."),
}


# ROADMAP 2.452: counters a lane renamed or split AFTER the last night export, so no night report holds them yet. The registry test
# accepts these as known until a night export carries them (then the entry is deleted); the old name stays labelled until then.
AWAITING_NIGHT: Dict[Tuple[str, str], str] = {
    ("notes_not_written", "not_a_notehead:is_a_blot_at_a_stems_end"): "2.687 r7 (only with OMR_BOX_ON_A_STEM_IS_THE_STEMS on)",
    ("notes_not_written", "not_a_notehead:less_than_half_a_heads_ink"): "2.687 r5 (only with OMR_BOX_ON_A_STEM_IS_THE_STEMS on)",
    ("notes_not_written", "not_a_notehead:is_the_flag_at_a_stems_end"): "2.687 r5 (only with OMR_BOX_ON_A_STEM_IS_THE_STEMS on)",
    ("notes_not_written", "not_a_notehead:is_the_beam_at_a_stems_end"): "2.687 r5 (only with OMR_BOX_ON_A_STEM_IS_THE_STEMS on)",
    ("page_own_hollow_heads", "found"): "2.603 r2 census (only with OMR_HOLLOW_HEAD_LIKE_THE_PAGES_OWN on)",
    ("page_own_hollow_heads", "found_likeness_min"): "2.603 r2 census (only with OMR_HOLLOW_HEAD_LIKE_THE_PAGES_OWN on)",
    ("page_own_hollow_heads", "refused_by_why"): "2.603 r2 census (only with OMR_HOLLOW_HEAD_LIKE_THE_PAGES_OWN on)",
    ("page_own_hollow_heads", "closest_refusals"): "2.603 r2 census (only with OMR_HOLLOW_HEAD_LIKE_THE_PAGES_OWN on)",
    ("written", "notes_after_a_guessed_note_in_an_unjudged_bar"): "2.603 r2 (only with OMR_HOLLOW_HEAD_LIKE_THE_PAGES_OWN on)",
    ("written", "tied_bars_written_in_the_lower_voice"): "2.544 r2 (only with OMR_TIED_BAR_KEEPS_ITS_VOICE on)",
    ("written", "tied_bar_left_its_ties_lead_into_both_voices"): "2.544 r2 (only with OMR_TIED_BAR_KEEPS_ITS_VOICE on)",
    ("written", "tied_bar_notes_stem_written_as_read"): "2.544 r3 (only with OMR_TIED_BAR_KEEPS_ITS_VOICE on)",
    ("written", "tied_bar_notes_stem_not_read"): "2.544 r3 (only with OMR_TIED_BAR_KEEPS_ITS_VOICE on)",
    ("written", "tied_bar_notes_chord_stem_read_both_ways"): "2.544 r3 (only with OMR_TIED_BAR_KEEPS_ITS_VOICE on)",
    ("written", "tied_bar_left_two_players_on_the_tied_beat"): "2.544 r2 (only with OMR_TIED_BAR_KEEPS_ITS_VOICE on)",
    ("written", "tied_bar_left_a_tied_stem_read_up"): "2.544 r2 (only with OMR_TIED_BAR_KEEPS_ITS_VOICE on)",
    ("written", "open_arc_red_words_replaced_by_the_kept_tie"): "2.544 r2 (only with OMR_TIE_UNDER_ANOTHER_CURVE_STAYS on)",
    ("written", "tie_kept_beside_another_curve"): "2.544 r2 (only with OMR_TIE_UNDER_ANOTHER_CURVE_STAYS on)",
    ("written", "tie_carries_the_accidental_within_a_bar"): "2.611 (unless OMR_TIE_CARRIES_ACCIDENTAL_WITHIN_BAR is off)",
    ("written", "tie_carry_within_a_bar_undone_not_written"): "2.611 (unless OMR_TIE_CARRIES_ACCIDENTAL_WITHIN_BAR is off)",
    ("written", "notes_before_the_hole_made_plain_by_column"): "2.630 (only with OMR_NOTE_BEFORE_THE_HOLE_PLAIN_BY_COLUMN on)",
    ("written", "notes_before_the_hole_made_plain_by_two_staves"): "2.630 (only with OMR_NOTE_BEFORE_THE_HOLE_PLAIN_BY_COLUMN on)",
    ("written", "notes_before_the_hole_column_agrees_own_doubt_stays"): "2.630 (only with OMR_NOTE_BEFORE_THE_HOLE_PLAIN_BY_COLUMN on)",
    ("written", "notes_before_the_hole_blue_column_silent"): "2.630 (only with OMR_NOTE_BEFORE_THE_HOLE_PLAIN_BY_COLUMN on)",
    ("written", "notes_before_the_hole_blue_column_disagrees"): "2.630 (only with OMR_NOTE_BEFORE_THE_HOLE_PLAIN_BY_COLUMN on)",
    ("written", "notes_before_the_hole_blue_column_witness_is_a_guess"): "2.630 (only with OMR_NOTE_BEFORE_THE_HOLE_PLAIN_BY_COLUMN on)",
    ("written", "notes_after_the_hole_stay_blue"): "2.630 (only with OMR_NOTE_BEFORE_THE_HOLE_PLAIN_BY_COLUMN on)",
    ("written", "rests_in_a_kept_bar_stay_blue"): "2.630 (only with OMR_NOTE_BEFORE_THE_HOLE_PLAIN_BY_COLUMN on)",
    ("written", "two_voice_bars_placed_past_a_cut_off_piece"): "2.633 (unless OMR_CUT_OFF_PIECE_IS_ANOTHER_BARS is off)",
    ("written", "two_voice_cut_off_pieces_not_counted"): "2.633 (unless OMR_CUT_OFF_PIECE_IS_ANOTHER_BARS is off)",
    ("written", "two_voice_bars_placed_over_a_guessed_length"): "2.724 (only with OMR_SECOND_PLAYER_OVER_A_GUESSED_LENGTH on)",
    ("written", "two_voice_bars_over_a_guessed_length_left_a_players_line_comes_out_short"): "2.724 (only with OMR_SECOND_PLAYER_OVER_A_GUESSED_LENGTH on)",
    ("written", "two_voice_bars_over_a_guessed_length_left_its_copy_would_be_written_plain"): "2.724 (only with OMR_SECOND_PLAYER_OVER_A_GUESSED_LENGTH on)",
    ("written", "solid_head_words_written"): "2.736 (only with OMR_SOLID_HEAD_WRITTEN_OR_MARKED on)",
    ("written", "held_staff_words_written"): "2.738 (c) (only with OMR_HELD_STAFF_ALWAYS_SHOWN on)",
}


# ---------------------------------------------------------------- the lookup
def _table() -> Dict[Tuple[str, str], Tuple[str, str]]:
    t: Dict[Tuple[str, str], Tuple[str, str]] = {}
    for sec, raw in _RAW.items():
        says = raw["says"]
        for kind in KINDS:
            for name in (raw.get(kind) or "").split():
                if (sec, name) in t:
                    raise ValueError("counter %s.%s is listed twice in counter_kinds" % (sec, name))
                t[(sec, name)] = (kind, says)
    return t


_TABLE = _table()


class UnlabelledCounter(KeyError):
    """The export report holds a counter `counter_kinds` does not label (ROADMAP 2.440)."""


def kind_of(section: str, counter: str = SELF) -> str:
    """LOSS | ROUTE | UNSORTED | COUNT for `(section, counter)`; raises UnlabelledCounter for a name the registry does not know."""
    return describe(section, counter)["kind"]


def describe(section: str, counter: str = SELF) -> Dict[str, Any]:
    """{kind, says, evidence, real_part} for one counter. Raises UnlabelledCounter if it is not labelled."""
    hit = _TABLE.get((section, counter))
    if hit is not None:
        kind, says = hit
        ev, real = NOTES.get((section, counter), (None, None))
        if ev is None and kind == ROUTE:
            ev = _ROUTE_EVIDENCE.get(section)
        return dict(kind=kind, says=says, evidence=ev, real_part=real)
    for sec, pat, kind, says, ev in WILDCARDS:
        if sec == section and fnmatch.fnmatchcase(counter, pat):
            return dict(kind=kind, says=says, evidence=ev, real_part=None)
    if counter == SELF and section in _RAW:      # a section with members, empty on this plate: nothing to count, nothing to label
        return dict(kind=COUNT, says="(empty on this plate) " + _RAW[section]["says"], evidence="code: the section's members are labelled", real_part=None)
    raise UnlabelledCounter("%s.%s is not labelled in tools/omr/staged/counter_kinds.py -- label it LOSS / ROUTE / UNSORTED / COUNT" % (section, counter))


def report_counters(report: Dict[str, Any]) -> List[Tuple[str, str]]:
    """Every `(section, counter)` the export report holds (a scalar, list or empty section is `(section, '<self>')`)."""
    out: List[Tuple[str, str]] = []
    for sec, val in report.items():
        if isinstance(val, dict) and val:
            out.extend((sec, str(k)) for k in val)
        else:
            out.append((sec, SELF))
    return out


def unlabelled(report: Dict[str, Any]) -> List[str]:
    """The `section.counter` names in `report` the registry does not label (empty = every counter says what it counts)."""
    bad = []
    for sec, c in report_counters(report):
        try:
            kind_of(sec, c)
        except UnlabelledCounter:
            bad.append("%s.%s" % (sec, c))
    return bad


def labelled_values(report: Dict[str, Any], kind: str) -> Dict[str, Any]:
    """`{section.counter: value}` of the counters of one kind (numbers only; a list/dict value is its length)."""
    out: Dict[str, Any] = {}
    for sec, c in report_counters(report):
        try:
            k = kind_of(sec, c)
        except UnlabelledCounter:
            continue
        if k != kind:
            continue
        v = report[sec] if c == SELF else report[sec][c]
        if isinstance(v, bool):
            continue
        if isinstance(v, (dict, list)):
            v = len(v)
        if isinstance(v, (int, float)):
            out["%s.%s" % (sec, c) if c != SELF else sec] = v
    return out


def tally(report: Dict[str, Any]) -> Dict[str, int]:
    """How many counters of each kind the report holds."""
    t = {k: 0 for k in KINDS}
    t["UNLABELLED"] = 0
    for sec, c in report_counters(report):
        try:
            t[kind_of(sec, c)] += 1
        except UnlabelledCounter:
            t["UNLABELLED"] += 1
    return t


def tag(section: str, counter: str = SELF) -> str:
    """'[ROUTE]' etc. for a reader to print beside a number; '[UNLABELLED]' (never a silent default) for an unknown name."""
    try:
        return "[%s]" % kind_of(section, counter)
    except UnlabelledCounter:
        return "[UNLABELLED]"


def section_split(report: Dict[str, Any], section: str) -> Dict[str, int]:
    """A section's numeric counters summed by kind, e.g. `arcs_not_written` -> {ROUTE: 2765, UNSORTED: 566}: the part that is bookkeeping, apart."""
    out: Dict[str, int] = {}
    body = report.get(section)
    if not isinstance(body, dict):
        return out
    for c, v in body.items():
        if isinstance(v, bool) or not isinstance(v, (int, float)):
            continue
        k = tag(section, str(c)).strip("[]")
        out[k] = out.get(k, 0) + int(v)
    return out


def split_line(report: Dict[str, Any], section: str, total_label: Optional[str] = None) -> str:
    """One printable line: `arcs_not_written 3791 = ROUTE 3225 + UNSORTED 566 (ROUTE is bookkeeping, never a loss)`."""
    sp = section_split(report, section)
    tot = sum(sp.values())
    parts = " + ".join("%s %d" % (k, sp[k]) for k in KINDS + ("UNLABELLED",) if k in sp)
    return "%s %d = %s%s" % (total_label or section, tot, parts or "-", "  (ROUTE is bookkeeping, not a loss; UNSORTED is not yet shown either way)" if "ROUTE" in sp else "")
