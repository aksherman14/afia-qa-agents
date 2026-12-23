# Security hygiene checks

Passive checks with GET and HEAD requests only, one request per check. This is not a penetration test.

| Group | What is checked |
|---|---|
| A. HTTPS | Certificate validity and expiry, redirects, TLS versions, mixed content |
| B. Headers | HSTS, content security policy, frame options, nosniff, referrer and permissions policies |
| C. Cookies | `Secure`, `HttpOnly` and `SameSite`, and nothing tracking before consent |
| D. Exposure | A short fixed list of files and endpoints that should not be public |
| E. Versions | Visible components compared with public advisories, only when the version is certain |
| F. Secrets | Secret-key patterns in public pages and scripts. Findings are redacted. |
| G. Scripts | Daily inventory of third-party script domains, to spot anything new |
| H. Domain | SPF, DMARC, CAA, DNSSEC and domain expiry |
| I. Reputation | Public blocklists and signs of injected content |
| J. Sign-in pages | Visible bot protection and safe password-reset wording |

Each result is **PASS**, **WARN**, **FAIL** or **NOT CHECKED**, and is kept so changes stand out.
