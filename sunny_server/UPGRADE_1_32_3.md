# 1.32.3 — Weekly ticket operating days

Each ticket/price option has weekday checkboxes (Monday–Sunday) and Select all. Checked days mean the ticket operates; uncheck a recurring closed day. No days selected means unavailable all week. Existing tickets default to all seven days. The field appears both in group ticket pricing and the individual ticket calendar.

Service-wide date limits/closures still override ticket dates and weekdays. Server checks enforce the schedule for pricing, cart, checkout and payment initiation. Public calendars disable days when no ticket operates; card pricing searches the next eligible weekday. Existing paid orders/payment history are not rewritten; schedule conflicts remain visible to staff.

After the standard database backup:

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

On the group pricing form, choose operating days for each ticket and save. Select all is only a UI convenience; the saved weekdays are validated server-side. No email is sent by this migration.
