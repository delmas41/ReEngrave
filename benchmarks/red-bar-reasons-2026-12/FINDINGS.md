# 2.464 — the change report counts every red bar, each with the reason it was first lost (STAGED; a counter, exported file byte-identical)

Manager-written from the lane report (hook refused the lane's write). Branch `lane-2.464` 1e0771c3f on main 8098c4779. Code
`tools/omr/staged/red_bar_reasons.py`; `export.py` (`build()` keeps `_place_refused`; `to_musicxml` adds `report["red_bar_reasons"]`);
`counter_kinds.py` (COUNT + AWAITING_NIGHT -- delete those entries after the next night export); `lane_report.py` prints the table. Replay `run.py`.

## Cause and lesson
The export marks a bar red three ways, counted in three places (unread `empty_bars_padded`, red `bars_written_red`, partial `partial_bars`);
lane_report printed the red kind only and no reason; unread was never printed. **Lesson:** name only refusals of the bar's OWN marks -- the
first pass mixed in pieces of other marks (clipped fragments of the next staff), which 2.457 had already filtered as scrap.
## Reasons (first loss, stages in order)
`no_box_drawn`, `box_refused:<r>`, `rest_box_refused:<r>`, `value_narrowed`, `bar_sum_long|short_with_guessed_value|_all_read`, `bar_sum_mixed`,
`doubled_staff_copy`, `only_pieces_of_other_marks`, `boxes_written_bar_not_placed`. Ignored as not the bar's own: `export._NOT_A_GAP_REASONS`,
clipped_fragment, on_a_dynamic_letter, duplicate boxes, belongs_to_a_nearer_staff.
## Table (frozen sample, 20261210-night adjudicate replay; totals = 2.457's census: Litolff 51/83/45, Brahms 6/74/30)
Litolff unread 51: value_narrowed 16, no_box_drawn 12, too_narrow 11, wide_box_unread 3, stem_end_ink_disagrees 3, doubled copy 3, rests 3.
Litolff red 83: value_narrowed 32, short_all_read 17, long_guessed 9, long_all_read 7, short_guessed 4, too_narrow 4, rests 6, mixed 2, head_cut 2.
Litolff partial 45: value_narrowed 34, rest_stroke_into_a_head 4, stem_end_ink_disagrees 3, too_narrow 2, other 2.
Brahms unread 6: value_narrowed 3, bar_not_placed 2, rest 1. Brahms red 74: value_narrowed 29, long_all_read 8, rest_clipped_by_crop 8,
long_guessed 7, short_all_read 5, short_guessed 4, other rests 7, other 6. Brahms partial 30: value_narrowed 20, too_narrow 5, rests 4, arc tail 1.
(Before 1e0771c3f partial rest refusals printed as `box_refused:`; now `rest_box_refused:`.)
## Controls
Planted refused head -> `box_refused:ink_is_a_whole_rest`. 2.457's 22 crop-checked bars (ours): 11/11 no_box_drawn; 6/6 value_narrowed; too_narrow
4/5 (fifth a doubled copy). Brahms "red long, nothing refused": 4/6 are value_narrowed on the record. `value_narrowed` first may hide a missed
flag beside it (not separated). File byte-identical vs main (cmp) + a byte-compare unit test; 69 + 208 tests pass.
