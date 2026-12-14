# 1.35.0 — Email imported supplier tickets at the counter

In the employee ticket dialog, the email section has **Loại vé đính kèm email**:

- **Vé theo mẫu Sunny Go** retains the existing PDF attachment.
- **Vé gốc của nhà cung cấp** attaches the original imported supplier PDF/images for the already-confirmed ticket selection. Staff must open/check each listed file and tick a separate original-ticket review confirmation before sending. Email content, styling and recipient review remain editable as before.

Keep the existing ticket selection/confirmation step first. The generated Sunny PDF remains available for viewing/printing, but choosing original attachments sends the supplier artwork rather than that generated PDF.

## Source handling and safeguards

- When all pages of a source PDF are selected, the file is attached byte-for-byte. If only some pages are selected, only those pages are copied into a PDF, retaining the supplier page artwork/QRs; the source file is not edited.
- A PDF page/image containing both selected and unselected tickets is rejected. Ask the supplier for a separate file, split it correctly before importing, or use the Sunny Go PDF.
- Pages without selected tickets are not included. A partially selected digitally signed PDF is rejected rather than invalidating its signature.
- Selected JPEG/PNG source images are attached individually as original bytes. Internal source ZIP archives are never attached to customers.
- New imports store per-source hashes. Older batches can use verified original/composite source hashes when available; unverifiable legacy/replacement batches require reimport instead of silently trusting files. New copies preserve verified source hashes.
- Preview/download and sending retain ownership, login, payment, current-version and selected-QR checks. Total attachments are limited to 20 MB. An original-file review is required server-side, not just by JavaScript.
- The email record saves attachment kind, names, sizes and hashes/pages for audit. A retry cannot silently change an already-sent attachment kind. Email templates/signatures and SMTP uncertainty handling remain unchanged.

## Deploy

Adds `legacy.0017_original_ticket_email`. Back up the SQLite database first.

```bash
cd /home/sunny-ticket
sudo git pull --ff-only origin main
sudo systemctl stop sunny-web
sudo bash -c 'set -a; . /etc/sunny-sepay.env; set +a; cd /home/sunny-ticket/sunny_server; .venv/bin/python manage.py migrate --settings=config.settings.live'
```

Continue only if migration succeeds:

```bash
sudo bash -c 'set -a; . /etc/sunny-sepay.env; set +a; cd /home/sunny-ticket/sunny_server; .venv/bin/python manage.py collectstatic --noinput --settings=config.settings.live'
sudo systemctl start sunny-web
sudo systemctl status sunny-web --no-pager -l
```

Refresh the staff page, reopen the booking and choose supplier originals in the email section. Already-sent messages are not changed or resent automatically.

Validation: 27 related backend tests passed covering exact-byte original PDFs/images, page filtering, same-page exclusion, tampering, legacy verification/copy, owner/payment/CSRF checks, send-once behavior and existing PDF/email workflows. The browser email editor test passed with original selection, preview links, mandatory review and correct send payload. Critical Python lint, migration drift and whitespace checks passed. No production customer email was sent by tests.
