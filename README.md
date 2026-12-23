![AFIA QA Agents](.github/assets/banner.webp)

# AFIA QA Agents

[![tests](https://github.com/aksherman14/afia-qa-agents/actions/workflows/tests.yml/badge.svg)](https://github.com/aksherman14/afia-qa-agents/actions/workflows/tests.yml) ![Python](https://img.shields.io/badge/Python-3.12-2447D8?logo=python&logoColor=white) ![Playwright](https://img.shields.io/badge/browser-Playwright-2447D8) ![Agents](https://img.shields.io/badge/AI%20agents-16-2447D8)

AI agents that test and audit [AFIA](https://afiaon.com), a live multi-vendor marketplace, the way a careful QA team would.

## At a glance

| | |
|---|---|
| **The problem** | A live store changes every day, and broken pages or wrong claims go unnoticed. |
| **What this does** | Tests the store daily, audits all of it every Saturday, and retests every fix. |
| **The team** | 16 agents: 3 scheduled leads and 13 specialists |
| **What keeps it safe** | Read-only. It stops before payment, so no order is ever placed. |
| **Who decides** | The owner. Agents only report. |
| **Proof** | 46 issues tracked and 17 fixed in the first month. The weekly score rose from 66 to 79. |

![16 agents in five groups: scheduled leads, shopping, trust, quality, and record and report](.github/assets/agents.webp)

## The scheduled leads

| Agent | Runs (Eastern) | Role | Not allowed to | Output |
|---|---|---|---|---|
| [Seller dashboard](.claude/agents/seller-e2e.md) · [details](agents/seller-e2e.md) | Daily, 7:03 AM | Checks every seller screen in a signed-in browser | Type a password, or change a setting | Results for the other leads |
| [Daily incremental](.claude/agents/daily-incremental.md) · [details](agents/daily-incremental.md) | Sun–Fri, 8:41 AM | Finds what changed, retests open issues, runs the buyer test | Place an order, or repeat old news | Short message, only what's new |
| [Weekly master](.claude/agents/weekly-master.md) · [details](agents/weekly-master.md) | Saturday, 7:23 AM | Leads the full audit and resets the baseline | Hide a test that couldn't run | PDF report and score |

## The specialists

| Agent | Area | Job | Rule it can't break |
|---|---|---|---|
| [Site mapper](.claude/agents/site-mapper.md) | Discovery | Finds every page and what changed since last time. | Never open a link that changes something, such as delete or log out. |
| [Store function tester](.claude/agents/store-function-tester.md) | Function | Tests search, filters, sorting, forms and error pages. | Never submit a form that reaches a real person. |
| [Buyer journey tester](.claude/agents/buyer-journey-tester.md) | Buyer experience | Shops as a guest from first page to the payment step. | Stop at the payment step. An order request must be blocked. |
| [Halal integrity checker](.claude/agents/halal-integrity-checker.md) | Halal integrity | Compares halal claims with the ingredients and certificates shown. | Never rule that a product is halal or haram. A qualified person decides. |
| [Content editor](.claude/agents/content-editor.md) | Content | Checks spelling, contradictions, placeholders and outdated text. | Never invent a product fact to fill a gap. |
| [Policy checker](.claude/agents/policy-checker.md) | Policies | Compares written policies with how the store behaves. | Never give legal advice or write a legal conclusion. |
| [Security hygiene checker](.claude/agents/security-hygiene-checker.md) | Security hygiene | Runs the ten groups of passive security checks. | Passive GET and HEAD requests only. No payloads, guessing or exploitation. |
| [Performance tester](.claude/agents/performance-tester.md) | Performance | Measures speed and page errors on a phone. | Never load-test the live store. |
| [Accessibility tester](.claude/agents/accessibility-tester.md) | Accessibility | Checks contrast, labels, keyboard use and touch size. | Never claim full compliance from automated checks alone. |
| [SEO checker](.claude/agents/seo-checker.md) | SEO | Checks titles, structured data, redirects and indexing. | Never suggest hidden text, fake reviews or copied content. |
| [Market analyst](.claude/agents/market-analyst.md) | Market | Tracks comparable marketplaces and researches feature ideas. | Use public pages only, and never create an account to look inside. |
| [Issue registrar](.claude/agents/issue-registrar.md) | Tracking and retests | Keeps one record for every issue, and retests what was fixed. | Never close an issue because it "looks fine". |
| [Report builder](.claude/agents/report-builder.md) | Reporting | Turns the register into the daily message or weekly PDF. | Never soften, hide or round away a bad result. |

Every area has been part of the weekly audit since November 2026. On December 22, 2026 each one got its own agent file, so it can also run alone, for example only the policy check after a policy change.

## The production run

```mermaid
flowchart TD
    W[Weekly master<br/>Saturday, 7:23 AM] --> M[Site mapper]
    M --> A[Shopping<br/>function, buyer journey]
    M --> B[Trust<br/>halal, content, policies, security]
    M --> C[Quality<br/>speed, accessibility, SEO]
    M --> K[Market analyst]
    S[Seller dashboard<br/>daily, 7:03 AM] --> I
    A --> I[Issue registrar]
    B --> I
    C --> I
    I --> R[(Issue register)]
    D[Daily incremental<br/>Sun to Fri, 8:41 AM] --> I
    R --> D
    R --> P[Report builder]
    K --> P
    P --> N{{Anything new?}}
    N -->|no| Q[One quiet line]
    N -->|yes| H[Owner decides<br/>and fixes]
    H --> T{{Retest with evidence}}
    T -->|still broken| R
    T -->|fixed| F[Closed]
    F -->|comes back| R
```

### The life of an issue

```mermaid
stateDiagram-v2
    [*] --> OPEN: found and confirmed
    OPEN --> FIXED: retest with evidence
    FIXED --> REOPENED: problem returns
    REOPENED --> FIXED: retest with evidence
    OPEN --> ACCEPTED_RISK: owner accepts it
    ACCEPTED_RISK --> OPEN: owner changes their mind
```

[Every step, gate and failure in detail](docs/workflow.md)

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
| [`.claude/agents/`](.claude/agents) | All the agents, ready to run |
| [`agents/`](agents) | Longer instructions for the three scheduled leads |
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
