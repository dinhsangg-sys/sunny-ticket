# 1.33.3 — Restore same-origin ticket PDF previews

The global private-response CSP used `frame-ancestors 'none'` even on views explicitly decorated with `xframe_options_sameorigin`. Browsers enforce CSP and consequently blocked the existing counter ticket PDF iframe despite its `X-Frame-Options: SAMEORIGIN` header.

The middleware now aligns its default CSP with explicit response headers: SAMEORIGIN views receive `frame-ancestors 'self'`; other views still receive `frame-ancestors 'none'`. Existing explicit CSP headers are preserved. This also restores the already-authorized embedded ticket report preview. No paths, permission checks, PDF integrity checks, payment status checks, or file storage locations are changed. Browser-supplied request headers cannot opt a view into embedding.

An actual PDF was rendered in the Edge native PDF iframe on loopback with the updated headers and visually checked. Header regression tests verify alignment, restrictive defaults, preservation of stricter policies, private caching, and the existing counter PDF authorization/integrity checks.

## Deploy

No migration or static changes:

```bash
cd /home/sunny-ticket
sudo git pull --ff-only origin main
sudo systemctl restart sunny-web
sudo systemctl status sunny-web --no-pager -l
```

Reload `/counter/`, reopen the booking and its ticket preview. If the production proxy injects an additional restrictive CSP/X-Frame-Options header, inspect and align that proxy policy rather than disabling clickjacking protection globally.
