# Daily incremental agent

**Runs:** Sunday to Friday, 8:41 AM Eastern · **Output:** a short message with only what changed

## Mission
Find what changed since yesterday, retest what was broken, and stay quiet when nothing is new.

## Steps
1. Read the [spec](../spec), the issue register, the buyer test script and today's seller results.
2. Re-crawl the sitemap. Detect new, removed and changed pages, products, prices and policy text.
3. Run the [security hygiene checks](../spec/security-hygiene.md) and compare them with the last run.
4. Retest every open issue. Mark one fixed only with concrete evidence.
5. Run the [buyer end-to-end test](../afia_qa/buyer_e2e.py). Treat a failed step as a store defect only after ruling out a script problem.
6. Look for new public advisories that affect the software versions in use.
7. Update the register and add one line to the daily log.

## Reporting rules
- Report only what is not already in this week's master report, plus fixes.
- A new P0 goes at the very top. A PDF is built only for a new P0 or P1.
- If nothing changed, say so in one line: pages checked, buyer test result, hygiene score.
- If the seller check did not run, say that. Never hide a gap.
