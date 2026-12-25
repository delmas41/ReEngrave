"""ROADMAP 2.647 -- the documentation index (`python3 -m tools.docindex`) and the short CLAUDE.md cannot quietly rot.

WHY (Sean, 2026-12-24): *"clean up all our documentation so that when a question comes up it is easy and clear to find
answers"*. The same week a question he had answered two months earlier was carried to him again, and a probe reopened
what an earlier probe had closed. The answers existed and could not be found. Probe CQ's lesson the same night: a second
home for a fact, named by no upkeep rule, goes stale without a sound.

So the index keeps NO copy of the documents -- it reads them on every call -- and the little that is hand-kept is
checked here:

  * `tables.MARKS`: every mark's words must name at least one headline in the tree, and no two marks share a key;
  * `sean_questions.tsv`: every row's own words must still stand in the file it names, and an ANSWERED row's answer too;
  * `docs/find-an-answer.md`: every file and command it names is in the tree;
  * CLAUDE.md: every `[N.k]` it gives is a heading of `docs/rules.md` and every heading there is pointed at; sections
    1-8 and rules 1-10 keep their numbers (code comments cite them); and it stays under its word budget -- it regrew
    from 1,844 to 4,376 words in ten weeks by dated rules pasted in whole.

NOT TESTED HERE, ON PURPOSE: that every line of the live documents that speaks of a question to Sean is in the
register. The manager appends to those documents many times a night; a fast-tier test that went red on each new line
would be noise in every lane's run. That check is `python3 -m tools.docindex --check`, run at a landing.

CONTROLS THAT CAN FAIL (CLAUDE.md rule 7), each on a throwaway tree built from real lines of the documents: a register
row whose words are gone; an answered row whose answer is gone; a line that says a question is owed and is in no row;
a front door that names a missing file; a closing word in a ROADMAP row.
"""
from __future__ import annotations

import io
import pathlib
import re
import tempfile
import unittest
from contextlib import redirect_stdout
from unittest import mock

from tools.docindex import __main__ as M
from tools.docindex import sources as S
from tools.docindex import tables as T

ROOT = pathlib.Path(__file__).resolve().parents[3]
WORD_BUDGET = 3300        # CLAUDE.md; 3,227 on 2026-12-24. Over budget: the detail goes to docs/rules.md, one sentence stays.


def _run(*argv):
    buf = io.StringIO()
    with redirect_stdout(buf):
        rc = M.main(list(argv))
    return rc, buf.getvalue()


class TestTheTables(unittest.TestCase):
    def test_every_word_list_compiles_and_keys_are_unique(self):
        keys = [k for k, _n, _r in T.MARKS]
        self.assertEqual(len(keys), len(set(keys)))
        for _k, _n, rx in T.MARKS:
            re.compile(rx)
        for _n, rx in T.STATE_WORDS:
            re.compile(rx)
        re.compile(T.DEAD_WORDS)
        re.compile(T.QUESTION_WORDS)

    def test_every_mark_names_something_in_the_tree(self):
        by = M._by_mark(ROOT)
        self.assertEqual([k for k, items in by.items() if not items and k != "unsorted"], [])

    def test_every_mark_of_the_brief_has_a_block(self):
        keys = {k for k, _n, _r in T.MARKS}
        for want in ("staff", "barline", "clef", "key", "meter", "notehead", "far-notehead", "hollow-notehead", "whole-note",
                     "stem", "beam", "flag", "dot", "rest", "accidental", "tie-slur", "articulation", "dynamic", "word",
                     "hairpin", "ornament", "instrument", "bar-number"):
            self.assertIn(want, keys)

    def test_a_headline_is_sorted_by_its_words_and_an_unnamed_one_is_kept(self):
        self.assertEqual(S.marks_of("TIES AND SLURS JUDGED BY INK"), ["tie-slur"])
        self.assertIn("far-notehead", S.marks_of("A NOTEHEAD BEYOND THE STAFF IS PLACED BY ITS LEDGER LINES"))
        self.assertEqual(S.marks_of("MORE MACHINE ROOM TONIGHT"), [])          # goes to `unsorted`, counted, never dropped
        by = M._by_mark(ROOT)
        self.assertEqual(sum(1 for i in S.everything(ROOT) if not S.marks_of(i.headline)), len(by["unsorted"]))


class TestTheSourcesAreRead(unittest.TestCase):
    def test_the_documents_parse_into_items_with_places(self):
        d, r, f, fi = S.decisions(ROOT), S.rows(ROOT), S.facts(ROOT), S.findings(ROOT)
        self.assertGreater(len(d), 1000)
        self.assertGreater(len(r), 600)
        self.assertGreater(len(f), 90)
        self.assertGreater(len(fi), 2000)
        text = (ROOT / S.DECISIONS).read_text().split("\n")
        for it in d[:5] + d[-5:]:
            self.assertEqual(text[it.line - 1], it.body)                         # the place is the line

    def test_his_words_come_out_exactly_as_the_file_quotes_them(self):
        ln = '- 2026-12-24 · Sean · A TEST LINE. Asked *"is it a tie?"*: *"Yes, blue"*. OURS: nothing.'
        with tempfile.TemporaryDirectory() as t:
            root = pathlib.Path(t)
            (root / "docs").mkdir()
            (root / S.DECISIONS).write_text("# Decisions\n\n" + ln + "\n")
            (it,) = S.decisions(root)
        self.assertEqual(it.quotes(), ["is it a tie?", "Yes, blue"])
        self.assertEqual(it.date, "2026-12-24")

    def test_a_row_shows_both_states_when_its_first_and_last_words_disagree(self):
        row = "| 9.1 | A THING | **dropped (dead at zero).** built, NOT merged |"
        label, tail = S.row_state(row)
        self.assertEqual(label, "starts DROPPED, ends BUILT OFF")
        self.assertTrue(S.closing(label))
        self.assertEqual(S.row_state("| 9.2 | A THING | built and tested. **LANDED ON 2026-12-01** |")[0], "LANDED")
        self.assertEqual(S.row_state("| 9.3 | A THING | a sentence that has stopped nowhere |")[0], "see the row")
        self.assertTrue(tail.endswith("NOT merged"))

    def test_the_cause_table_is_read_or_refused_never_guessed(self):
        sec, cs = S.causes(ROOT)
        self.assertIsNotNone(sec)
        if cs:                                                                   # the newest recount is in the known form
            self.assertGreater(len(cs), 10)
            for name, li, br in cs:
                self.assertRegex(li, r"^\d+(\+\d+)?$")
                self.assertRegex(br, r"^\d+(\+\d+)?$")
        with tempfile.TemporaryDirectory() as t:
            root = pathlib.Path(t)
            p = root / S.LEDGER
            p.parent.mkdir(parents=True)
            p.write_text("## The ledger recounted BY CAUSE (2026-12-30)\n- THE TABLE: prose with no counts in the known form.\n")
            sec2, cs2 = S.causes(root)
            self.assertIsNotNone(sec2)
            self.assertEqual(cs2, [])                                            # it says it could not read it


class TestTheRegisterOfQuestions(unittest.TestCase):
    def test_every_row_still_finds_its_words(self):
        dead, _loose = M.register_problems(ROOT)
        self.assertEqual(dead, [], "a row of tools/docindex/sean_questions.tsv points at words that are gone: correct the row")

    def test_states_are_known_and_answered_rows_name_an_answer(self):
        for r in M.register(ROOT):
            self.assertIn(r["state"], M.STATES, r["_line"])
            if r["state"] == "ANSWERED":
                self.assertTrue(r["answer_src"] and r["answer_anchor"], r["_line"])

    def _tree(self, t, decisions, register):
        root = pathlib.Path(t)
        (root / "docs").mkdir()
        (root / S.DECISIONS).write_text(decisions)
        reg = root / "reg.tsv"
        reg.write_text(register)
        return root, reg

    def test_controls_a_dead_pointer_a_dead_answer_and_an_unsorted_line(self):
        real = [ln for ln in (ROOT / S.DECISIONS).read_text().split("\n") if "not put back to him" in ln][0]
        with tempfile.TemporaryDirectory() as t:
            root, reg = self._tree(t, "# Decisions\n\n" + real + "\n",
                                   "OPEN\t2026-01-01\tdocs/DECISIONS.md\twords that are in no line\t\t\t\n"
                                   "ANSWERED\t2026-01-01\tdocs/DECISIONS.md\tnot put back to him\tdocs/DECISIONS.md\tan answer that is nowhere\t\n")
            with mock.patch.object(M, "REGISTER", reg):
                dead, loose = M.register_problems(root)
            self.assertEqual(len(dead), 2)
            self.assertIn("no longer in", dead[0])
            self.assertIn("the answer's words are not in", dead[1])
            self.assertEqual(loose, [])                                          # the real line IS covered by the second row
        with tempfile.TemporaryDirectory() as t:
            root, reg = self._tree(t, "# Decisions\n\n" + real + "\n", "# empty register\n")
            with mock.patch.object(M, "REGISTER", reg):
                dead, loose = M.register_problems(root)
            self.assertEqual(dead, [])
            self.assertEqual([(rel, i) for rel, i, _s in loose], [(S.DECISIONS, 3)])   # a line that speaks of a question, in no row

    def test_a_line_that_only_denies_a_question_is_not_one(self):
        rx = re.compile(T.QUESTION_WORDS, re.I)
        self.assertIsNone(rx.search("Lesson learned. No question for Sean."))
        self.assertIsNone(rx.search("a count above zero is reported, never passed over."))
        self.assertIsNotNone(rx.search("OURS, not put back to him: the upper note is the first voice"))
        self.assertIsNotNone(rx.search("the manager had named two as next and been passed over twice"))


class TestTheFrontDoor(unittest.TestCase):
    def test_every_file_and_command_it_names_is_in_the_tree(self):
        self.assertEqual(M.front_door_problems(ROOT), [])

    def test_control_a_missing_file_is_named(self):
        with tempfile.TemporaryDirectory() as t:
            root = pathlib.Path(t)
            (root / "docs").mkdir()
            (root / M.FRONT_DOOR).write_text("see `docs/no-such-page.md` and run python3 -m tools.no_such_module\n")
            probs = M.front_door_problems(root)
        self.assertEqual(len(probs), 2)

    def test_the_commands_answer(self):
        rc, out = _run("mark")
        self.assertEqual(rc, 0)
        self.assertIn("tie-slur", out)
        rc, out = _run("lane", "2.643")
        self.assertEqual(rc, 0)
        self.assertIn("ROADMAP 2.643", out)
        rc, out = _run("sean", "ledger", "lines")
        self.assertEqual(rc, 0)
        self.assertIn("docs/DECISIONS.md:", out)
        rc, out = _run("dead", "tremolo")
        self.assertEqual(rc, 0)
        rc, out = _run("toc", S.LEDGER)
        self.assertEqual(rc, 0)
        self.assertIn("Probe", out)
        rc, out = _run("waiting", "clef")
        self.assertEqual(rc, 0)
        self.assertIn("ASKED, NO ANSWER ON FILE", out)

    def test_dead_ends_include_the_page_facts_tried_and_rejected_section(self):
        kinds = {it.kind for it, _why in M.dead_items(ROOT)}
        self.assertEqual(kinds, {"row", "fact", "decision", "finding"})


class TestClaudeMdStaysShortAndPointsTrue(unittest.TestCase):
    def setUp(self):
        self.claude = (ROOT / "CLAUDE.md").read_text()
        self.rules = (ROOT / "docs" / "rules.md").read_text()

    def test_every_pointer_is_a_heading_and_every_heading_is_pointed_at(self):
        refs = set(re.findall(r"`\[(\d+\.\d+)\]`", self.claude))
        heads = set(re.findall(r"^### (\d+\.\d+) ", self.rules, re.M))
        self.assertEqual(sorted(refs - heads), [], "CLAUDE.md points at a rule number docs/rules.md does not have")
        self.assertEqual(sorted(heads - refs), [], "docs/rules.md has a rule CLAUDE.md never states: add its one sentence")

    def test_sections_and_rules_keep_their_numbers(self):
        for n, name in enumerate(("What the product is", "The ten rules", "The stage model", "What the output may say",
                                  "Page conventions every lane needs", "How a session works", "The detector in one paragraph",
                                  "Where everything else lives"), 1):
            self.assertTrue(f"\n## {n}. {name}" in self.claude, f"section {n} '{name}' lost its number or name")
        for n in range(1, 11):
            self.assertTrue(re.search(rf"\n{n}\. \*\*", self.claude), f"rule {n} lost its number")
        flat = " ".join(self.claude.split())
        for gate in ("No lane without proof of reach", "Three test-time rules", "Landing", "Boxes identify; the ink is read",
                     "every loss is counted by what caused it", "Nothing boxed or seen is dropped",
                     "Nothing uncertain is ever written unmarked"):
            self.assertTrue(gate in flat, f"CLAUDE.md no longer states: {gate}")

    def test_the_word_budget(self):
        n = len(self.claude.split())
        self.assertLessEqual(n, WORD_BUDGET, f"CLAUDE.md is {n} words (budget {WORD_BUDGET}): keep one plain sentence there and put "
                                             "the quote, the date and the case in docs/rules.md under the same number")

    def test_control_the_pointer_check_can_fail(self):
        refs = set(re.findall(r"`\[(\d+\.\d+)\]`", self.claude + " `[9.9]`"))
        heads = set(re.findall(r"^### (\d+\.\d+) ", self.rules, re.M))
        self.assertEqual(sorted(refs - heads), ["9.9"])


if __name__ == "__main__":
    unittest.main()
