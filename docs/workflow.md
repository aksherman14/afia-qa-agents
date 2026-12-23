# A week of testing a live store

The agents share one issue register, so each run starts from what the last one learned.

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

## Step by step

| Step | Starts when | Who | Produces | Gate to pass |
|---|---|---|---|---|
| 1. Seller check | Daily, 7:03 AM | Seller dashboard | Pass or fail for each screen | Signed in, and nothing saved or submitted |
| 2. Map | Each run starts | Site mapper | Every page, and what changed | One request a second at most |
| 3. Shop | The map is ready | Store function tester, Buyer journey tester | Results for each function, and a guest order stopped before payment | The order request is blocked, and the cart ends empty |
| 4. Check trust | The map is ready | Halal, content, policy and security agents | Findings with evidence | Halal and legal questions go to a person |
| 5. Check quality | The map is ready | Performance, accessibility and SEO agents | Measurements and findings | Repeated and measured, not guessed |
| 6. Record | Findings arrive | Issue registrar | New, open, fixed or reopened | Evidence and a date |
| 7. Report | The register is updated | Report builder | A quiet line, a message or the PDF | Counts match the register |
| 8. Fix | The owner reads it | The owner | A change in the store | Retested the next day |

The daily run repeats steps 2, 3, 4 and 6 only for what changed or is still open. The market analyst joins once a week.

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

Open the repo in Claude Code and ask for an agent by name, for example *"Use policy-checker."* The live schedule is in [`schedule.yaml`](../schedule.yaml).

```bash
python -m pytest -q
python -m afia_qa.register examples/daily-run.json
```
