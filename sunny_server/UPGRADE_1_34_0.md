# 1.34.0 — Manual ticket delivery through WhatsApp, Zalo and LINE

The employee ticket dialog now includes a separate app-delivery panel for the issued, paid, current PDF. Staff can review/edit a formal English message, copy it, download the private PDF, open a supported contact channel and manually send the PDF/message to the correct customer. No platform message is sent by the server.

## Platform behavior

- WhatsApp uses the official `https://wa.me/` click-to-chat link, optionally with a full international phone number and encoded message. The browser/platform may offer WhatsApp Web or an installed app. With no phone number, staff chooses the recipient.
- Zalo opens `https://chat.zalo.me/`. Staff can instead use the installed Zalo PC client and paste the copied text. A reliable documented desktop app deep-link/pre-filled-message mechanism is not assumed.
- LINE's documented `https://line.me/R/share?text=...` link is offered on mobile only. LINE's official documentation explicitly excludes Windows/macOS LINE PC from URL-scheme support. On a desktop, the LINE button copies/prepares the message and tells staff to open LINE PC manually, choose the customer, attach the downloaded PDF and send. No deprecated `line://` or invented native URI scheme is used.

Sources: https://faq.whatsapp.com/5913398998672934/ ; https://help.zalo.me/tai-zalo/ ; https://developers.line.biz/en/docs/line-login/using-line-url-scheme/ .

## Staff confirmation

After actually sending, choose the channel, enter the recipient's name/account/phone, check the confirmation box, and press **Xác nhận đã gửi qua ...**. History records the staff account, server time, channel, recipient, message snapshot and PDF hash. It is an employee attestation, not a platform delivered/read receipt.

Preparing, copying, opening an app, or downloading never records a send. Confirmation uses the existing counter view/create permissions and booking ownership checks. It rejects unpaid/archived/stale/corrupt PDFs. Request UUIDs prevent duplicate records when the same confirmation is retried. Email state, revenue, payments and online queue statuses are not modified. No signed/public PDF URL is included in the app message; staff attaches the file manually.

## Deploy

This release adds migration `legacy.0016_counter_ticket_channel_send`. Back up the SQLite database first. Then:

```bash
cd /home/sunny-ticket
sudo git pull --ff-only origin main
sudo systemctl stop sunny-web
sudo bash -c 'set -a; . /etc/sunny-sepay.env; set +a; cd /home/sunny-ticket/sunny_server; .venv/bin/python manage.py migrate --settings=config.settings.live'
```

Continue only after migration succeeds:

```bash
sudo bash -c 'set -a; . /etc/sunny-sepay.env; set +a; cd /home/sunny-ticket/sunny_server; .venv/bin/python manage.py collectstatic --noinput --settings=config.settings.live'
sudo systemctl start sunny-web
sudo systemctl status sunny-web --no-pager -l
```

Refresh the staff page and reopen the booking's ticket dialog. All app operations require staff verification of the recipient and attachment; desktop app opening/delivery cannot be detected by the website. No real customer messages are sent by deployment or tests.

Validation: 28 distinct related backend tests passed across the counter PDF, email, payment and manual-channel suites (shared tests were rerun in both commands). Browser checks passed for prepare/copy/download, channel-specific URLs/fallback, no automatic confirmation, explicit attestation, safe history rendering and stable retry identifiers, plus regression of the email editor/send workflow. Critical Python lint, migration drift and whitespace checks passed. Real desktop apps and actual customer delivery were not exercised.
