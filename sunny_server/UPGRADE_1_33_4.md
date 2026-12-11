# 1.33.4 — Formal English counter ticket email

Counter ticket delivery now sends HTML and plain-text alternatives with the same Sunny Go layout and contact signature used by online ticket emails. The standard English message includes the booking reference, service, English ticket category, quantity, total paid, entrance scanning instructions, validity-date/admission-time guidance, and a service-specific wish. PDF attachments and the existing payment/version/ownership/send-once checks are unchanged.

The standard salutation is `Dear Valued Guest,`: counter bookings currently store the cashier's username in `customerName`, so it must not be used as the guest name. Staff can still edit the draft for an individual customer. A booking's system date is not presented as the visit date; admission dates/times are taken from the attached ticket.

No saved shared template, or the exact original Vietnamese default, uses the new English default automatically. Other saved custom templates remain intact. Full-access administrators can select **Dùng mẫu tiếng Anh Sunny Go** under **Mẫu email gửi vé**, review it, then click **Lưu mẫu dùng chung**. Selecting this button alone does not save or send anything. Custom bodies are escaped in the HTML design, and the shared contact footer is included. LINE appears only if its valid URL is configured.

## Deploy

No new migration or dependency changes:

```bash
cd /home/sunny-ticket
sudo git pull --ff-only origin main
sudo bash -c 'set -a; . /etc/sunny-sepay.env; set +a; cd /home/sunny-ticket/sunny_server; .venv/bin/python manage.py collectstatic --noinput --settings=config.settings.live'
sudo systemctl restart sunny-web
sudo systemctl status sunny-web --no-pager -l
```

Refresh the employee page and reopen the booking's email editor to load a new draft. Previously sent emails and archived sent content are not rewritten or resent.

Validation: 23 counter ticket/email and shared online email regression tests passed. The browser template-editor test passed, including choosing the new default without saving/sending, custom drafts, and explicit send. The HTML was rendered and visually inspected. Critical Python lint, migration drift and whitespace checks passed. Test emails use an in-memory backend; production delivery is not exercised.
