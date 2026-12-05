# 1.33.1 — Customer checkout and email presentation

- Public ticket/cart/checkout/order amounts use dots for thousands in both languages (for example 1.260.000 đ). Email totals keep English VND formatting.
- Paid cart bookings display the exact requested title `Payment successfully` / `Booking đã thanh toán thành công.` with formal acknowledgement and WhatsApp/Zalo assistance details. Sent-ticket orders continue to say tickets were sent. Repeated POSTs on an already-paid order redirect to its status instead of displaying a misleading pending-payment error.
- Payment receipts use `Dear Mr./Ms.`, the requested formal copy and the shared Sunny Go HTML design.
- Ticket delivery now includes matching HTML and plain-text bodies, booking/service/date/quantity details, the exact line `Please present your e-tickets for scanning at the entrance.`, a service-specific wish and the Sunny Go Vietnam signature/contact links. LINE appears only when a valid LINE URL is configured under Sunny contact channels. Email attachments remain private and are attached as before.
- Known Eco/High/VIP `Clas` typos are corrected for display; Adult/Child/Senior are normalized. Custom ticket names are retained. Historical pricing/booking snapshots are not edited.
- The staff attachment area explains select → upload/save → send. Sending is disabled when no saved attachment exists, or while a newly selected file remains unsaved. Upload/send success messages appear beside the files and failed requests focus the visible error. Server-side checks, send reservations and uncertain-outcome protection remain in place.

## Deploy

No new migrations or dependency changes in this release. Earlier required migrations must already be applied. After the usual backup:

```bash
cd /home/sunny-ticket
sudo git pull --ff-only origin main
sudo bash -c 'set -a; . /etc/sunny-sepay.env; set +a; cd /home/sunny-ticket/sunny_server; .venv/bin/python manage.py collectstatic --noinput --settings=config.settings.live'
sudo systemctl restart sunny-web
sudo systemctl status sunny-web --no-pager -l
```

Refresh open staff/public pages. New messages and deliberate ticket resends use the updated templates. Existing emails are not changed or resent automatically. SMTP acceptance cannot guarantee recipient inbox delivery; investigate provider logs if a customer still cannot locate the message.

Validation: all 127 online backend tests passed, including HTML ticket delivery with attachments, success feedback, paid-status copy, repeated POST handling, English labels, escaped customer input and contact links. Browser checks passed for cart/checkout at 320/390px and the unsaved-attachment send guard. Both email layouts were rendered and visually inspected. Critical Python lint, migration drift and whitespace checks passed. SMTP tests use an in-memory mailbox, not a production recipient.
