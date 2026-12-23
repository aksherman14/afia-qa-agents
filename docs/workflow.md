# A week of testing a live store

The agents share one issue register, so each run starts from what the last one learned.

```mermaid
flowchart TD
    S[Seller dashboard<br/>daily, 7:03 AM] --> R[(Issue register)]
    D[Daily incremental<br/>Sun to Fri, 8:41 AM] --> R
    W[Weekly master<br/>Saturday, 7:23 AM] --> R
    R --> D
    R --> W
    D --> N{{Anything new?}}
    N -->|no| Q[One quiet line]
    N -->|yes| M[Short message]
    W --> P[PDF report and score]
    M --> H[Owner decides and fixes]
    P --> H
    H --> T{{Retest with evidence}}
    T -->|still broken| R
    T -->|fixed| F[Closed]
    F -->|comes back| R
```

## Step by step

| Step | Starts when | Who | Produces | Gate to pass |
|---|---|---|---|---|
| 1. Seller check | Daily, 7:03 AM | Seller dashboard | Pass or fail for each screen | Signed in, and nothing saved or submitted |
| 2. Crawl | Daily, 8:41 AM | Daily incremental | New, changed and removed pages | One request a second at most |
| 3. Buy | During each audit | Buyer test | A guest order, stopped before payment | The order request is blocked, and the cart ends empty |
| 4. Retest | Open issues exist | Daily incremental | Fixed, open or reopened | Evidence and a date |
| 5. Report | Checks finish | Daily incremental | What's new, or one quiet line | Not reported before this week |
| 6. Audit | Saturday, 7:23 AM | Weekly master | PDF report and score | Counts in the report match the register |
| 7. Fix | The owner reads the report | The owner | A change in the store | Retested the next day |

## When something goes wrong

| What happens | Response |
|---|---|
| The seller login has expired | The agent stops, says so, and marks the seller tests as blocked. |
| A buyer step fails | Rule out a script problem first. Only then is it an issue. |
| A severe problem is found | It goes to the very top, and gets its own PDF. |
| A fixed issue returns | It reopens under the same ID, so its history stays together. |
| A check couldn't run | It is reported as blocked, with the reason. |

## What only a person can do

- Change the store.
- Sign in to the seller account.
- Accept a risk.
- Answer halal and legal questions, with a qualified person.

## Run it

Open the repo in Claude Code and ask for an agent by name, for example *"Use daily-incremental."* The live schedule is in [`schedule.yaml`](../schedule.yaml).

```bash
python -m pytest -q
python -m afia_qa.register examples/daily-run.json
```
