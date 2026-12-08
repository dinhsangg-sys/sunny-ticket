# 1.33.2 — Browser-length login sessions

Authenticated accounts receive a session cookie with no Expires/Max-Age. This applies to staff and Django admin logins. Existing persistent logins are converted on their next successful request. Anonymous booking/cart session lifetimes are unchanged. No unload JavaScript or logout beacon is used; changing tabs, refreshing, or closing one window while the browser remains open does not log out other working windows.

Browser session restoration can retain session cookies despite closing the application. On shared workstations, disable the browser's setting that resumes/restores the previous browsing session, close all browser windows, and use the logout button whenever handing over the till. The website cannot reliably detect the operating-system browser-exit event. See https://docs.djangoproject.com/en/5.2/topics/http/sessions/#browser-length-sessions-vs-persistent-sessions .

No new migration, dependency or static asset changes. Deploy:

```bash
cd /home/sunny-ticket
sudo git pull --ff-only origin main
sudo systemctl restart sunny-web
sudo systemctl status sunny-web --no-pager -l
```

After updating, log out and back in once. Verify that refreshing keeps the current login, while exiting the whole browser (with session restoration disabled) requires login again. Tests cover both login routes, cookie flags, existing-session conversion and preserving anonymous carts.
