"""ROADMAP 2.411: bycause.py sorts and attributes lost notes (pure parts)."""
import importlib.util, pathlib
p = pathlib.Path(__file__).resolve().parents[3] / "benchmarks" / "acceptance" / "overnight" / "bycause.py"
s = importlib.util.spec_from_file_location("bycause", p)
B = importlib.util.module_from_spec(s)
s.loader.exec_module(B)


def note(rg, x=100.0, y=50.0, page=5, kind="note"):
    return dict(kind=kind, rg=rg, page=page, cx=x, cy=y)


def test_classify_four_kinds():
    ch = [dict(kind="note", side="lost", rg=r, page=5, cx=x, cy=50.0, value="q") for r, x in
          [("g/1", 10.0), ("g/2", 200.0), ("g/3", 300.0), (None, 400.0), ("g/5", 500.0)]]
    tag = [note("g/1"), note("g/9", 200.5), note("g/3", kind="rest")]
    cls = [n["cls"] for n in B.classify(ch, [], tag)]
    assert cls == ["MOVE", "MOVE", "REPLACED", "COPY", "GONE"]


def test_attribute_one_switch_and_control_fails():
    lost = [dict(rg="g/1", page=5, cx=1.0, cy=1.0), dict(rg="g/2", page=5, cx=90.0, cy=1.0), dict(rg="g/3", page=5, cx=900.0, cy=1.0)]
    hosts = {"on": [note("g/3", 900.0, 1.0)], "OMR_A": [note("g/1", 1.0, 1.0)], "OMR_B": [],
             "all": [note("g/1", 1.0, 1.0), note("g/2", 90.0, 1.0)]}
    rows, problems = B.attribute(lost, hosts, ["OMR_A", "OMR_B"])
    assert [n["rg"] for n in rows["OMR_A"]] == ["g/1"]
    assert [n["rg"] for n in rows["combination (back only with all switches OFF)"]] == ["g/2"]
    assert [n["rg"] for n in rows["NOT LOST IN `on` (control fails)"]] == ["g/3"] and len(problems) == 1
