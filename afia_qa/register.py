"""Decide what a daily run should report.

The agent supplies the register and what it observed today. This module applies the
reporting rules, so "is this new?" never depends on a model's memory.
"""
from __future__ import annotations

import argparse
import json
from dataclasses import dataclass, field
from datetime import date

SEVERITIES = ("P0", "P1", "P2", "P3")
STATUSES = ("OPEN", "FIXED", "REOPENED", "ACCEPTED_RISK")


@dataclass
class DailyReport:
    day: str
    new: list[dict] = field(default_factory=list)
    reopened: list[dict] = field(default_factory=list)
    fixed: list[dict] = field(default_factory=list)
    unproven: list[str] = field(default_factory=list)

    @property
    def needs_pdf(self) -> bool:
        return any(i["severity"] in ("P0", "P1") for i in self.new)

    def to_markdown(self) -> str:
        if not (self.new or self.reopened or self.fixed or self.unproven):
            return f"QA daily check {self.day}: nothing new to report."
        out = [f"# QA daily check {self.day}"]
        for title, rows in (("New", self.new), ("Reopened", self.reopened)):
            if rows:
                out += ["", f"## {title}"]
                out += [f"- **{r['severity']} {r['id']}** {r['title']}" for r in rows]
        if self.fixed:
            out += ["", "## Fixed since the master report"]
            out += [f"- **{r['id']}** {r['title']} (evidence: {r['evidence']})" for r in self.fixed]
        if self.unproven:
            out += ["", "## Not counted as fixed: no evidence", "- " + ", ".join(self.unproven)]
        return "\n".join(out)


def apply_run(register: list[dict], observed: list[dict], retests: dict[str, dict],
              day: str | None = None) -> tuple[list[dict], DailyReport]:
    """Return the updated register and the report. Inputs are not modified.

    observed: issues seen today, each with id, severity and title.
    retests:  issue id -> {"passed": bool, "evidence": str} for open issues checked today.
    """
    day = day or date.today().isoformat()
    rows = {r["id"]: dict(r) for r in register}
    for r in rows.values():
        if r["status"] not in STATUSES:
            raise ValueError(f"{r['id']}: unknown status {r['status']!r}")
    report = DailyReport(day)

    for item in observed:
        if item["severity"] not in SEVERITIES:
            raise ValueError(f"{item['id']}: unknown severity {item['severity']!r}")
        row = rows.get(item["id"])
        if row is None:
            row = {**item, "status": "OPEN", "first_seen": day}
            rows[item["id"]] = row
            report.new.append(row)
        elif row["status"] == "FIXED":
            row.update(status="REOPENED", reopened=day)
            report.reopened.append(row)

    seen = {i["id"] for i in observed}
    for issue_id, result in retests.items():
        row = rows.get(issue_id)
        if row is None or issue_id in seen or row["status"] not in ("OPEN", "REOPENED"):
            continue
        if result.get("passed"):
            evidence = (result.get("evidence") or "").strip()
            if not evidence:
                report.unproven.append(issue_id)
                continue
            row.update(status="FIXED", fixed=day, evidence=evidence)
            report.fixed.append(row)

    report.new.sort(key=lambda r: SEVERITIES.index(r["severity"]))
    return list(rows.values()), report


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("run", help="JSON file with register, observed, retests and day")
    a = ap.parse_args()
    with open(a.run, encoding="utf-8") as f:
        d = json.load(f)
    _, report = apply_run(d["register"], d["observed"], d["retests"], d.get("day"))
    print(report.to_markdown())


if __name__ == "__main__":
    main()
