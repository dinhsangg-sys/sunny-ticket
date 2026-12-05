# 1.33.0 — Employee-controlled customer display

The employee sales interface at `/counter/` now has **Mở màn hình khách / Video quảng cáo** and **Ẩn QR trên màn hình khách**. Creating a SePay QR opens a staff preview, with a separate **Hiển thị cho khách thanh toán** button. Creating a QR alone does not interrupt the advertisement.

## Start of shift

1. Connect the HP monitor and choose Windows + P → Extend (Mở rộng).
2. Sign in to the employee sales page. Click **Mở màn hình khách / Video quảng cáo**; allow popups if prompted.
3. Drag the new customer window onto the HP monitor. Choose a local video (a browser-playable MP4 is suitable), then use **Toàn màn hình** or F11 and **Ẩn thiết lập**.
4. Keep the staff sales page on the main monitor. Both windows must use the same site origin, staff account and browser profile. No incognito/other-browser pairing or separate device is supported in this release.

The video loops locally and is not uploaded to the server. It is muted initially; staff can enable sound on the customer screen. Video selection is kept while that page stays open, including QR/video switches. Reloading or closing the customer page requires selecting the file again. Reopening the same named window from the staff button does not reload it when it is already on the customer screen.

## Payment

Create/open the booking's SePay QR, check the amount in the staff preview, and press **Hiển thị cho khách thanh toán**. The customer screen pauses the advertisement, retrieves the signed payment status from the existing server API, and shows the QR/amount/reference/countdown. The bank and amount are never taken from staff-supplied display data. If another QR is already visible, staff must confirm replacement.

Only the server-confirmed `paid` state shows success. Seven seconds later the video resumes. Cancelled/expired sessions hide the QR and return to video after seven seconds. A connection failure hides the QR and retries; it never declares payment successful. **Ẩn QR trên màn hình khách** returns to video but does not cancel an outstanding bank/payment session. Keep checking the booking's payment status as usual.

Each browser profile + staff account gets its own local pairing channel. Tokens travel only in that browser channel/memory and are not stored in URLs/localStorage. No new payment-write endpoint or client-side confirmation was added. The existing signed status token expiry and SePay webhook authorization remain unchanged. This implementation does not take over a VLC/native video player or automatically place a window on a particular physical monitor; initial placement/fullscreen is a staff action.

## Deploy

This release has no new database migration. If earlier releases have not been applied, apply their migrations first using the existing deployment procedure. After a backup:

```bash
cd /home/sunny-ticket
sudo git pull --ff-only origin main
sudo bash -c 'set -a; . /etc/sunny-sepay.env; set +a; cd /home/sunny-ticket/sunny_server; .venv/bin/python manage.py collectstatic --noinput --settings=config.settings.live'
sudo systemctl restart sunny-web
sudo systemctl status sunny-web --no-pager -l
```

Refresh the employee sales page after deployment.

## Validation

22 backend counter/SePay/customer-screen tests passed. Browser checks passed for the staff preview/publish flow, signed status fetch, temporary connection failure/recovery, server-confirmed payment on both windows, returning to video, local video pause/resume, cancellation and isolation between staff accounts/browser profiles. Critical Python lint and migration drift checks passed. Tests use mock bank responses; production payment and physical two-monitor placement must be checked on the actual till.
