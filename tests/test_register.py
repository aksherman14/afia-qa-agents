import copy

import pytest

from afia_qa.register import apply_run

OPEN = {"id": "UX-001", "severity": "P2", "title": "Filter broken", "status": "OPEN", "first_seen": "2026-01-01"}


def test_quiet_when_nothing_changed():
    _, rep = apply_run([OPEN], [OPEN], {}, "2026-01-02")
    assert rep.to_markdown() == "QA daily check 2026-01-02: nothing new to report."


def test_known_issue_is_not_new():
    _, rep = apply_run([OPEN], [OPEN], {}, "2026-01-02")
    assert rep.new == []


def test_new_issues_sorted_and_p0_needs_pdf():
    seen = [{"id": "A-1", "severity": "P3", "title": "a"}, {"id": "A-2", "severity": "P0", "title": "b"}]
    _, rep = apply_run([], seen, {}, "2026-01-02")
    assert [r["id"] for r in rep.new] == ["A-2", "A-1"] and rep.needs_pdf


def test_fix_requires_evidence():
    reg, rep = apply_run([OPEN], [], {"UX-001": {"passed": True, "evidence": " "}}, "2026-01-02")
    assert reg[0]["status"] == "OPEN" and rep.unproven == ["UX-001"] and not rep.fixed


def test_fix_with_evidence():
    reg, rep = apply_run([OPEN], [], {"UX-001": {"passed": True, "evidence": "works in Chrome"}}, "2026-01-02")
    assert reg[0]["status"] == "FIXED" and reg[0]["fixed"] == "2026-01-02" and len(rep.fixed) == 1


def test_seen_today_beats_a_passed_retest():
    reg, rep = apply_run([OPEN], [OPEN], {"UX-001": {"passed": True, "evidence": "x"}}, "2026-01-02")
    assert reg[0]["status"] == "OPEN" and not rep.fixed


def test_returning_issue_is_reopened():
    reg, rep = apply_run([{**OPEN, "status": "FIXED"}], [OPEN], {}, "2026-01-02")
    assert reg[0]["status"] == "REOPENED" and not rep.new and len(rep.reopened) == 1


def test_accepted_risk_stays_quiet():
    reg, rep = apply_run([{**OPEN, "status": "ACCEPTED_RISK"}], [OPEN], {}, "2026-01-02")
    assert reg[0]["status"] == "ACCEPTED_RISK" and "nothing new" in rep.to_markdown()


def test_inputs_are_not_modified():
    reg = [copy.deepcopy(OPEN)]
    apply_run(reg, [], {"UX-001": {"passed": True, "evidence": "x"}}, "2026-01-02")
    assert reg == [OPEN]


def test_unknown_severity_is_rejected():
    with pytest.raises(ValueError):
        apply_run([], [{"id": "A", "severity": "high", "title": "t"}], {}, "2026-01-02")
