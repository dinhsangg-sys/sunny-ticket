from django.core.management.base import BaseCommand,CommandError
from apps.online.support_mail import sync_mailbox

class Command(BaseCommand):
    help='Nhận email khách trả lời vào đúng yêu cầu hỗ trợ (IMAP TLS, không xóa thư).'
    def add_arguments(self,parser):parser.add_argument('--limit',type=int,default=50)
    def handle(self,*args,**options):
        try:result=sync_mailbox(options['limit'])
        except Exception as exc:
            # Do not expose connection strings, addresses, credentials or raw emails.
            raise CommandError('Không đồng bộ được hộp thư hỗ trợ ('+type(exc).__name__+'). Kiểm tra cấu hình IMAP, kết nối và lượt chạy khác.') from None
        self.stdout.write(str(result))
