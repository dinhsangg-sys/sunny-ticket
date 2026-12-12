# 1.34.1 — Withdraw app ticket sending

Removed the WhatsApp/Zalo/LINE handoff panel, its browser code and the manual-confirmation API from the employee ticket interface at the user's request. PDF viewing/downloading/printing and email delivery remain unchanged. Cached old clients cannot use the removed API; it now returns 404.

Migration 0016 and its historical record model are retained so installations that already applied 1.34.0 remain consistent and any recorded staff attestations are not deleted. There is no active interface or new write endpoint for those historical records. This release adds no database migration.

```bash
cd /home/sunny-ticket
sudo git pull --ff-only origin main
sudo bash -c 'set -a; . /etc/sunny-sepay.env; set +a; cd /home/sunny-ticket/sunny_server; .venv/bin/python manage.py collectstatic --noinput --settings=config.settings.live'
sudo systemctl restart sunny-web
```

Refresh the employee page and reopen the ticket dialog.

Validation: 19 related backend tests passed, covering the removed endpoint, counter PDF and email workflow. The browser email-editor/send test passed and verifies the app-delivery panel is absent. Migration drift and whitespace checks passed.
