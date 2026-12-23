# Safety rules

The audited store is live and takes real payments, so these rules override everything else.

| Rule | Detail |
|---|---|
| Read-only by default | No edits to content, products, prices, settings, plugins or code |
| One allowed exception for buyers | A guest cart with test data, always emptied at the end |
| Never place an order | Stop at the payment step. Never type card data. |
| Go slowly | At most one request per second. No load or stress testing. |
| Passive security checks only | No payloads, fuzzing, password attempts or exploitation |
| Never bypass a control | CAPTCHA, sign-in and permission walls stop the check |
| Protect data | If a check exposes something sensitive, record only the URL and stop |
| Never skip silently | A blocked test is reported with the reason and what is needed |

The agents investigate, verify and recommend. People decide and make the changes.
