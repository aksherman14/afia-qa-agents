![AFIA QA Agents](.github/assets/banner.webp)

# AFIA QA Agents

[![tests](https://github.com/aksherman14/afia-qa-agents/actions/workflows/tests.yml/badge.svg)](https://github.com/aksherman14/afia-qa-agents/actions/workflows/tests.yml) ![Python](https://img.shields.io/badge/Python-3.12-2447D8?logo=python&logoColor=white) ![Playwright](https://img.shields.io/badge/browser-Playwright-2447D8) ![Claude](https://img.shields.io/badge/agents-Claude-2447D8)

Three scheduled AI agents that test and audit [AFIA](https://afiaon.com), a live multi-vendor marketplace: a daily check for changes, a full audit every Saturday, and a daily seller dashboard check.

## The agents

| Agent | When (Eastern) | Job | Output |
|---|---|---|---|
| [Seller dashboard](agents/seller-e2e.md) | Daily, 7:03 AM | Checks every seller screen in a signed-in browser | Results for the other two agents |
| [Daily incremental](agents/daily-incremental.md) | Sun–Fri, 8:41 AM | Finds what changed, retests open issues, runs the buyer test | Short message, only what's new |
| [Weekly master](agents/weekly-master.md) | Saturday, 7:23 AM | Audits the whole site and resets the baseline | PDF report and score |

```mermaid
flowchart TD
    S[Seller dashboard agent] --> R[(Issue register)]
    D[Daily incremental agent] --> R
    W[Weekly master agent] --> R
    R --> D
    R --> W
    D --> M[Short message:<br/>new, fixed, reopened]
    W --> P[PDF report and score]
    M --> H[Owner decides and fixes]
    P --> H
    H -->|retest with evidence| D
```

## Results in the first month

From November 21 to December 22, 2026:

| | |
|---|---|
| Issues tracked | **46** |
| Fixed and verified by retest | **17** |
| Weekly audit score | **66 → 79** out of 100 |

Open findings are kept private. The score is the agents' own measure, not an outside certification.

## Design choices

- **Quiet by default.** The daily agent reports only what changed since Saturday. No news is one line.
- **Evidence before "fixed".** An issue closes only after a retest with proof, and reopens under the same ID if it returns.
- **Safe on production.** The agents are read-only, with narrow, written exceptions. See the [safety rules](spec/safety-rules.md).
- **No hidden gaps.** A test that couldn't run is reported as blocked, with the reason.
- **People decide.** The agents recommend. They never change the store, and halal or legal questions go to a qualified person.

## What's in this repo

| Path | What it holds |
|---|---|
| [`agents/`](agents) | Instructions for each agent |
| [`spec/`](spec) | Audit scope, safety rules, security checks, severity levels |
| [`schedule.yaml`](schedule.yaml) | When and where each agent runs |
| [`afia_qa/buyer_e2e.py`](afia_qa/buyer_e2e.py) | Guest buyer test that stops before payment |
| [`afia_qa/register.py`](afia_qa/register.py) | Reporting rules as code: new, fixed or reopened |
| [`examples/`](examples) | Made-up sample input and the report it produces |

The live agents run as scheduled Claude tasks with fuller private instructions. This repo is the public edition: condensed instructions, a simplified buyer test with an added network-level order block, and the reporting rules written as tested code.

## Try it

```bash
pip install -r requirements.txt && playwright install chromium

python -m pytest -q                                   # uses a small fake store
python -m afia_qa.register examples/daily-run.json    # prints a sample daily report

# Only on a store you own or have permission to test
QA_BASE_URL=https://staging.example.com python -m afia_qa.buyer_e2e
```

The tests click "Place order" on the fake store on purpose and confirm that the request is blocked.
