# 1.32.2 — Payment receipt and ticket resend

Validation: all 120 online backend tests passed, including payment receipt idempotency/failure, attachment permissions, explicit reopen/resend and active-send protection. Migration drift check and critical Python lint passed. Email tests use an in-memory mailbox; production SMTP delivery must be verified on the server.

New QR-paid cart bookings send the customer an English HTML/plain-text receipt after the payment transaction commits. It includes the amount, reference, services and dates, and explains that Sunny Go is preparing tickets for a separate email. Admin notification remains separate. Receipt failure cannot undo payment. A conditional database reservation prevents duplicate sends; uncertain SMTP outcomes are not automatically retried.

Existing paid bookings are not emailed automatically by migration. Staff can use **Gửi xác nhận đã thanh toán** on the booking when its receipt state is pending.

On paid orders marked sent/external/uncertain, **Sửa / Gửi lại vé cho khách** requires an explicit confirmation and reason before reopening. It keeps ticket files, payment records and prior completion details. Staff can then remove/add files and send. Reopening is audited; a new send reserves the order before SMTP. An active send cannot be reopened until its five-minute reconciliation window. Do not reopen without first checking the previous send.

## Existing Ubuntu installation

Back up the SQLite database using the existing backup procedure before migration. Then:

```bash
cd /home/sunny-ticket
sudo git pull --ff-only origin main
sudo systemctl stop sunny-web
sudo bash -c 'set -a; . /etc/sunny-sepay.env; set +a; cd /home/sunny-ticket/sunny_server; .venv/bin/python manage.py migrate --settings=config.settings.live;'
```

Continue only if migration succeeds. Online ticket attachments use `private_online_tickets`, which is separate from counter tickets (`private_counter`). If `ONLINE_TICKET_ROOT` is overridden in settings, use that configured directory instead of the default below. Never move tickets into public media/static.

```bash
sudo mkdir -p /home/sunny-ticket/sunny_server/private_online_tickets
sudo chown -R mapp:$(id -gn mapp) /home/sunny-ticket/sunny_server/private_online_tickets
sudo chmod 700 /home/sunny-ticket/sunny_server/private_online_tickets
sudo bash -c 'set -a; . /etc/sunny-sepay.env; set +a; cd /home/sunny-ticket/sunny_server; .venv/bin/python manage.py collectstatic --noinput --settings=config.settings.live'
sudo systemctl start sunny-web
sudo systemctl status sunny-web --no-pager -l
```

Check an existing paid order: open it, send the payment receipt if appropriate; reopen ticket processing with a reason; attach the correct tickets; confirm and send. Reopening does not itself send mail. A successful SMTP result means the server accepted the message, not that the inbox received/read it. On uncertain outcomes inspect mail provider logs before retrying. Diagnostics log exception class and SMTP status code without passwords/message contents.
