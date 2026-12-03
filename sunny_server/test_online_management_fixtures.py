"""Isolated render fixtures. Never opens the business database or sends real email."""
import os,json,tempfile
from pathlib import Path
os.environ.setdefault('DJANGO_SETTINGS_MODULE','config.settings.development')
import django
django.setup()
from django.conf import settings
from django.core.management import call_command
from django.db import connections
from django.test import Client
from django.utils import timezone
from apps.accounts.models import User
from apps.legacy.models import Workspace
from apps.online.models import Service,Article,OnlinePrice
with tempfile.TemporaryDirectory() as folder:
    settings.DATABASES['default']['NAME']=str(Path(folder)/'preview.sqlite3');settings.MEDIA_ROOT=Path(folder)/'media'
    settings.ALLOWED_HOSTS=['testserver','sunnygovn.com'];settings.SOUVENIRS_ENABLED=True;settings.ONLINE_CHECKOUT_ENABLED=True;settings.ONLINE_PAYMENT_OWNER='preview-admin';settings.COUNTER_EMAIL_ENABLED=True;settings.EMAIL_BACKEND='django.core.mail.backends.locmem.EmailBackend';settings.DEFAULT_FROM_EMAIL='preview@example.test'
    settings.SEPAY_ENABLED=True;settings.SEPAY_MODE='test';settings.SEPAY_WEBHOOK_SECRET='preview-only-secret-01234567890123456789';settings.SEPAY_BANK_CODE='TestBank';settings.SEPAY_GATEWAY='Test Bank';settings.SEPAY_ACCOUNT_NUMBER='0123456789';settings.SEPAY_ACCOUNT_NAME='SUNNY TEST'
    call_command('migrate',verbosity=0)
    admin=User.objects.create_superuser('preview-admin',password='preview-only-password',role='admin')
    Workspace.objects.create(pk=1,data={'ticketTypes':[{'id':'eco','name':'Eco','product':'Hội An','active':True}],'suppliers':[{'id':'s','name':'Hidden supplier','active':True}],'costPrices':[{'id':'cost','ticketId':'eco','supplierId':'s','price':400000,'from':'2020-01-01','isDefault':True}],'bookings':[]})
    service=Service.objects.create(title='Một buổi tối đáng nhớ ở Hội An',slug='hoi-an',ticket_id='eco',summary='Chậm lại một nhịp để cảm nhận vẻ đẹp của phố Hội qua một trải nghiệm được chuẩn bị chu đáo.',body='Đọc kỹ ngày sử dụng và thông tin vé trước khi đặt. Đây là nội dung thử giao diện, không phải dịch vụ đang mở bán.',published=True,title_en='An evening to remember in Hoi An',summary_en='Slow down and discover the charm of Hoi An through a thoughtfully planned local experience.',body_en='Read your ticket conditions and visit date before booking. This is a layout fixture, not a live offer.')
    OnlinePrice.objects.create(service=service,price=600000,starts_on=timezone.localdate())
    Article.objects.create(title='Đi chậm một chút, thấy Hội An nhiều hơn',slug='di-cham',summary='Từ những con ngõ nhỏ đến nhịp sống ven sông, một góc nhìn để bắt đầu hành trình của bạn.',body='Bài viết thử bố cục. Không xuất bản lên website thật.',published=True)

    from apps.online.models import ServiceTicketGroup,ServiceOption
    group=ServiceTicketGroup.objects.create(service=service,name='ECO',name_en='ECO')
    ServiceOption.objects.create(service=service,group=group,group_name='ECO',audience='adult',title='ECO adult',ticket_id='eco',online_price=540000,published_price=600000,strike_published_price=True)
    from html import escape
    from apps.online.richtext import MARKER
    description='Là màn mở đầu hoành tráng, Sinh Mệnh mở ra câu chuyện về Hội An.\n' * 18
    service.body=MARKER+'<figure data-sunny-image-detail="1" data-title="Màn 1: Sinh Mệnh" data-title-en="Act 1: Life" data-description-en="Discover the story of Hoi An through this opening act." data-description="'+escape(description,quote=True)+'"><img src="/online/inline-images/'+'a'*32+'/" alt="Màn 1: Sinh Mệnh"><figcaption>Màn 1: Sinh Mệnh</figcaption></figure>'
    service.body_en=MARKER+'<p>Life introduction</p>'+service.body[len(MARKER):]+'<p>Wedding introduction</p>'
    if os.environ.get('SUNNY_MEDIA_FIXTURE')=='1':
        video='<figure data-sunny-image-detail="1" data-title="Video giới thiệu" data-description="Video minh họa" data-title-en="Introduction video" data-description-en="A video introduction" data-media-kind="video" data-media-src="/online/inline-media/'+'b'*32+'/mp4/"><img src="/online/inline-images/'+'a'*32+'/" alt="Video"><figcaption>Video giới thiệu</figcaption></figure>'
        audio='<figure data-sunny-image-detail="1" data-title="Thuyết minh âm thanh" data-description="Nghe câu chuyện Hội An" data-title-en="Audio introduction" data-description-en="Listen to the story" data-media-kind="audio" data-media-src="/online/inline-media/'+'c'*32+'/wav/"><figcaption>Âm thanh</figcaption></figure>'
        service.body+=video+audio;service.body_en+=video+audio
    if os.environ.get('SUNNY_MAP_FIXTURE')=='1':
        points=[{'id':'one','number':1,'x':25,'y':50,'title':'Khu vực một','titleEn':'First area','description':'Giới thiệu khu vực','descriptionEn':'Area introduction','imageSrc':'/online/inline-images/'+'a'*32+'/'},{'id':'two','number':2,'x':70,'y':40,'title':'Khu vực hai','description':'Chỉ có mô tả'},{'id':'three','number':3,'x':55,'y':70,'title':'Âm thanh','mediaKind':'audio','mediaSrc':'/online/inline-media/'+'c'*32+'/wav/'}]
        map_html='<figure data-sunny-map="1" data-map-title="Bản đồ Ký Ức" data-map-title-en="Memories map" data-map-points="'+escape(json.dumps(points),quote=True)+'"><img src="/online/inline-images/'+'a'*32+'/"><figcaption>Bản đồ Ký Ức</figcaption></figure>'
        service.body=MARKER+'<p>Trước bản đồ</p>'+map_html+'<p>Sau bản đồ</p>'
        service.body_en=MARKER+'<p>Independent English introduction</p>'
    service.save()
    user=Client();user.force_login(admin)
    output={'service':user.get('/admin/online/service/'+str(service.pk)+'/change/').content.decode(),'group':user.get('/admin/online/serviceticketgroup/'+str(group.pk)+'/change/').content.decode(),'public':user.get('/services/hoi-an/?lang=vi').content.decode(),'prices':user.get('/services/hoi-an/prices/',{'date':str(timezone.localdate())}).json()}
    output['public_en']=user.get('/services/hoi-an/?lang=en').content.decode()
    output['i18n']=user.get('/admin/jsi18n/').content.decode()
    if os.environ.get('SUNNY_SUPPORT_FIXTURE')=='1':
        from apps.online.models import SupportRequest,SupportMessage,CartOrder
        import uuid
        customer=Client()
        values={'submission_id':str(uuid.uuid4()),'name':'Alex Guest','email':'alex@example.test','phone':'+84932548145','subject':'Please check my booking','body':'I would like to check the date for my tickets.'}
        output['contact']=customer.get('/contact/?lang=en').content.decode()
        output['contact_vi']=customer.get('/contact/?lang=vi').content.decode()
        output['contact_success']=customer.post('/contact/?lang=en',values).content.decode()
        ticket=SupportRequest.objects.get()
        user.post('/online/support/'+str(ticket.pk)+'/',{'action':'reply','reply_id':uuid.uuid4(),'body':'Hello Alex, your request is being checked. We will confirm the visit date by email.'})
        SupportMessage.objects.create(request=ticket,direction='customer',body='Thank you! Please let me know when the tickets are ready.',header_id='fixture-inbound')
        output['support_process']=user.get('/online/support/'+str(ticket.pk)+'/').content.decode()
        output['support_queue']=user.get('/online/support/?status=all').content.decode()
        output['conversation']={'status':'Cần phản hồi','items':[{'id':100000,'direction':'customer','body':'A new email reply while you are typing.','actor':'Alex Guest','time':'03/12/2026 14:00','delivery':''}]}
        output['complaints']=customer.get('/help/complaints/?lang=en').content.decode()
        order=CartOrder.objects.create(request_id=uuid.uuid4(),session_hash='test',fingerprint='test',customer_name='Alex',email='alex@example.test',phone='+84932548145',total=540000,status='paid',email_state='sent')
        output['lookup']=customer.post('/orders/lookup/?lang=en',{'code':order.code,'email':order.email}).content.decode()
        output['home']=customer.get('/discover/?lang=vi').content.decode()
    if os.environ.get('SUNNY_WORK_COUNTS_FIXTURE')=='1':
        from apps.online.models import SupportRequest,CartOrder
        import uuid
        SupportRequest.objects.create(submission_id=uuid.uuid4(),name='Guest',email='guest@example.test',phone='+84932548145',subject='Help')
        CartOrder.objects.create(request_id=uuid.uuid4(),session_hash='test',fingerprint='test',customer_name='Guest',email='guest@example.test',phone='+84932548145',total=100,status='paid')
        output['management']=user.get('/management/').content.decode()
        output['admin_home']=user.get('/admin/').content.decode()
    if os.environ.get('SUNNY_CASH_CONFIRMATION_FIXTURE')=='1':
        from apps.online.models import CartOrder,OnlineOrder
        from apps.online.cash_confirmation import send_confirmation
        from django.core import mail
        import uuid
        cash=CartOrder.objects.create(request_id=uuid.uuid4(),session_hash='test',fingerprint='test',customer_name='Alex Guest',email='alex@example.test',phone='+84932548145',total=540000,payment_method='cash',cash_requested_at=timezone.now(),delivery_note='Hotel in Da Nang — please call before arrival.')
        OnlineOrder.objects.create(request_id=uuid.uuid4(),cart=cash,service=service,session_hash='test',fingerprint='test',customer_name=cash.customer_name,email=cash.email,phone=cash.phone,visit_date=timezone.localdate(),qty=1,unit_price=540000,total=540000,snapshot={'title':'Ký Ức Hội An','title_en':'Hoi An Memories Show','option':'Eco · Người lớn','option_en':'Eco · Adult'})
        send_confirmation(cash.pk)
        output['cash_confirmation']=mail.outbox[-1].alternatives[0][0]
        output['cash_lookup']=user.post('/orders/lookup/?lang=vi',{'code':cash.code,'email':cash.email}).content.decode()
    connections.close_all()
    print(json.dumps(output))
