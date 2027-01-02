"""ROADMAP 2.771: the test selector and the nightly run, on a small synthetic package."""
from __future__ import annotations

import os
import pathlib
import subprocess

import pytest

from tools.omr.tests import covering as C
from tools.omr.tests import nightly as N

FILES = {
    "tools/__init__.py": "",
    "tools/pkg/__init__.py": "",
    "tools/pkg/low.py": "def low_rule(x):\n    return x\n",
    "tools/pkg/mid.py": "from tools.pkg import low\n\ndef middle_step(x):\n    return low.low_rule(x)\n\n"
                        "def other_step(x):\n    return x\n",
    # a lazy import, and a registry filled by a decorator
    "tools/pkg/registry.py": "RULES = []\n\ndef register(f):\n    RULES.append(f)\n    return f\n\n"
                             "def run_all(x):\n    from tools.pkg import plugin\n    return [f(x) for f in RULES]\n",
    "tools/pkg/plugin.py": "from tools.pkg.registry import register\n\n@register\ndef plugged_in_rule(x):\n    return x\n",
    "tools/pkg/switches.py": "import os\n\ndef enabled():\n    return os.environ.get('OMR_PKG_SWITCH', '1') != '0'\n",
    "tools/tests/__init__.py": "",
    "tools/tests/test_top.py": "from tools.pkg.mid import middle_step\n\ndef test_a():\n    assert middle_step(1) == 1\n",
    "tools/tests/test_other.py": "from tools.pkg import mid\n\ndef test_b():\n    assert mid.other_step(1) == 1\n",
    "tools/tests/test_run_all.py": "from tools.pkg import registry\n\ndef test_c():\n    registry.run_all(1)\n",
    "tools/tests/test_switch.py": "def test_d(monkeypatch):\n    monkeypatch.setenv('OMR_PKG_SWITCH', '0')\n",
    "tools/tests/test_by_string.py": "def test_e(monkeypatch):\n    monkeypatch.setattr('tools.pkg.low.low_rule', len)\n",
    "tools/tests/test_tree.py": "import pathlib\n\ndef test_f():\n    list(pathlib.Path('.').rglob('*.py'))\n",
    "tools/tests/test_alone.py": "def test_g():\n    pass\n",
}


@pytest.fixture()
def repo(tmp_path):
    for rel, text in FILES.items():
        p = tmp_path / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(text)
    env = dict(os.environ, GIT_AUTHOR_NAME="t", GIT_AUTHOR_EMAIL="t@t", GIT_COMMITTER_NAME="t",
               GIT_COMMITTER_EMAIL="t@t")
    for args in (["init", "-q"], ["add", "-A"], ["commit", "-qm", "base"]):
        subprocess.run(["git", "-C", str(tmp_path), *args], check=True, env=env)
    return tmp_path


def picked(repo, **edits):
    for rel, (old, new) in {k.replace("__", "/") + ".py": v for k, v in edits.items()}.items():
        p = repo / rel
        p.write_text(p.read_text().replace(old, new))
    sel = C.select(repo, "HEAD")
    return {t.rsplit("/", 1)[-1] for t in sel["tests"]}, sel


def test_a_change_reaches_through_imports_and_strings_but_not_the_neighbour(repo):
    got, _ = picked(repo, tools__pkg__low=("return x", "return x + 0"))
    assert got == {"test_top.py", "test_by_string.py", "test_tree.py"}


def test_the_unit_is_the_name_not_the_module(repo):
    got, _ = picked(repo, tools__pkg__mid=("def other_step(x):\n    return x", "def other_step(x):\n    return +x"))
    assert got == {"test_other.py", "test_tree.py"}


def test_a_rule_filled_by_a_decorator_is_covered_by_whoever_runs_the_registry(repo):
    got, _ = picked(repo, tools__pkg__plugin=("return x", "return x or x"))
    assert "test_run_all.py" in got and "test_top.py" not in got


def test_a_changed_switch_selects_the_tests_that_name_it(repo):
    got, sel = picked(repo, tools__pkg__switches=("!= '0'", "== '1'"))
    assert sel["switches"] == ["OMR_PKG_SWITCH"] and "test_switch.py" in got


def test_a_docstring_or_comment_only_change_selects_only_the_tree_wide_tests(repo):
    got, sel = picked(repo, tools__pkg__low=("    return x", '    """Says x."""  # c\n    return x'))
    assert got == {"test_tree.py"} and not sel["everything"]


def test_a_hub_says_run_everything(repo, monkeypatch):
    got, sel = picked(repo, tools__pkg__low=("return x", "return x + 0"))
    assert not sel["everything"]                       # 3 of 7: under the limit
    monkeypatch.setattr(C, "HUB_SHARE", 0.25)
    assert C.select(repo, "HEAD")["everything"]


def test_the_harness_says_run_everything(repo):
    (repo / "pytest.ini").write_text("[pytest]\n")
    assert C.select(repo, "HEAD")["everything"]


def test_replaying_a_commit_reads_that_commit_not_the_working_tree(repo):
    (repo / "tools/pkg/low.py").write_text("def low_rule(x):\n    return x + 0\n")
    assert "tools/pkg/low.py" not in C.select(repo, "HEAD", "HEAD")["files"]
    assert C.read_tree(repo, "HEAD")["tools/pkg/low.py"] == FILES["tools/pkg/low.py"]


def test_owner_is_the_newest_commit_on_a_module_the_test_names_itself(repo):
    graph = C.Graph(C.read_tree(repo))
    commits = [("newest, deep", ["tools/pkg/low.py"]), ("older, direct", ["tools/pkg/mid.py"])]
    assert N.owners(["tools/tests/test_top.py"], graph, commits) == {"tools/tests/test_top.py": "older, direct"}


def test_the_summary_is_at_most_fifteen_lines():
    r = dict(ok=False, date="2027-01-02", commit="abc", passed=1, failed=40, skipped=0, notes=["WARNING x"] * 3,
             check=256, check_before=255, docindex_ok=True, minutes=41.0, peak_load=20.0, log="/x/pytest.log",
             failures={f"tools/omr/tests/test_{i}.py": [["test_a", "test_b"], "abc"] for i in range(30)})
    lines = N.summary_lines(r)
    assert len(lines) <= 15 and lines[0].startswith("FAIL") and any("more failing files" in s for s in lines)
    assert lines[-1].startswith("41 min")


def test_a_stale_record_lock_is_reported_and_left_in_place(tmp_path):
    lock = tmp_path / "library" / "_shared-records" / ".record-load.lock"
    lock.mkdir(parents=True)
    assert N.stale_record_lock(tmp_path) is None
    os.utime(lock, (0, 0))
    assert "stale" in N.stale_record_lock(tmp_path) and lock.exists()


def test_our_lock_refuses_a_live_holder_and_takes_over_a_dead_one(tmp_path):
    lock = tmp_path / ".lock"
    assert N.take_lock(lock)
    assert not N.take_lock(lock)                       # this process is alive
    (lock / "pid").write_text("999999999")
    assert N.take_lock(lock)


def test_waiting_for_load_gives_up_at_the_limit():
    naps = []
    assert N.wait_for_load(15, 3, sleep=naps.append, load=lambda: (40.0, 0, 0)) == (False, 3.0)
    assert N.wait_for_load(15, 3, sleep=naps.append, load=lambda: (1.0, 0, 0))[0]
