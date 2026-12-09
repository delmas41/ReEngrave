"""ROADMAP 2.409 -- `OMR_SWITCH_BOUNDARIES_KEEP_REAL_NOTES` is a deny-list flag, default ON (Sean 2026-12-08 "Land on"). STAGED ADJUDICATE + EVALUATE."""
import pytest

from tools.omr.staged import stem_group_ink as sgi


def test_unset_means_on(monkeypatch):
    monkeypatch.delenv(sgi.ENV_KEEP_REAL, raising=False)
    assert sgi.keep_real_notes_enabled() is True


@pytest.mark.parametrize("v", ["0", "", "false", "no", "off", " OFF "])
def test_disabled_values(monkeypatch, v):
    monkeypatch.setenv(sgi.ENV_KEEP_REAL, v)
    assert sgi.keep_real_notes_enabled() is False


@pytest.mark.parametrize("v", ["1", "true", "yes", "on"])
def test_enabled_values(monkeypatch, v):
    monkeypatch.setenv(sgi.ENV_KEEP_REAL, v)
    assert sgi.keep_real_notes_enabled() is True
