from django.contrib import admin
from django.contrib.auth import views as auth
from django.urls import path,include
from apps.online.views import public_root
from apps.legacy import views
from apps.legacy.payment_methods import report_api as payment_methods_api,report_page as payment_methods_page
from apps.legacy.booking_cancellation import cancel_booking,cancellations
from apps.legacy import sepay, card_fees, customer_screen
from apps.legacy.counter_tickets import original_preview
from apps.legacy.counter import counter_page, counter_api
from apps.legacy.counter_details import booking_detail
from apps.legacy.counter_payment import confirm_payment, reopen_payment
from apps.legacy.counter_email_template import email_template_page, email_template_api
from apps.legacy.counter_tickets import replace_tickets, reread_tickets
from apps.legacy.counter_report import report_page, report_api, report_detail, report_file
from apps.legacy.counter_tickets import booking_tickets, ticket_qr, generate_tickets, tickets_pdf, email_tickets, email_draft
from apps.legacy.operations import operations, quote
from apps.legacy.copy_prices import copy_prices
from apps.legacy.bulk_receipts import bulk_receipts, bulk_supplier_payments
from apps.audit.views import feed as notification_feed
urlpatterns = [path('api/counter/ticket-batches/<uuid:batch_id>/originals/',original_preview),path('api/counter/ticket-batches/<uuid:batch_id>/originals/<int:index>/',original_preview),path('counter/customer-screen/',customer_screen.page,name='counter-customer-screen'),path('api/admin-notifications/',notification_feed),path('api/reports/payment-methods/',payment_methods_api),path('reports/payment-methods/',payment_methods_page),path('api/bookings/<str:booking_id>/cancel/',cancel_booking),path('api/booking-cancellations/',cancellations),path('souvenirs/',include('apps.souvenirs.urls')),path('card-fees/',card_fees.management_page),path('api/card-fees/',card_fees.rates_api),path('api/counter/bookings/<str:booking_id>/card-fee-quote/',card_fees.quote_api),path('api/counter/bookings/<str:booking_id>/reopen-payment/',reopen_payment),path('api/sepay/webhook/',sepay.webhook),path('pay/sepay/',sepay.customer_page),path('api/sepay/display/',sepay.display_status),path('api/counter/bookings/<str:booking_id>/sepay/',sepay.create_intent),path('api/counter/sepay/intents/<uuid:intent_id>/',sepay.staff_intent),path('api/counter/ticket-batches/<uuid:batch_id>/email-draft/',email_draft),path('counter/email-template/',email_template_page),path('api/counter/email-template/',email_template_api),path('api/counter/bookings/<str:booking_id>/confirm-payment/',confirm_payment),path('api/counter/ticket-batches/<uuid:batch_id>/reread/',reread_tickets),path('api/counter/bookings/<str:booking_id>/',booking_detail),path('api/counter/ticket-batches/<uuid:batch_id>/replace/',replace_tickets),path('counter/report/',report_page),path('api/counter/report/',report_api),path('api/counter/report/<uuid:batch_id>/',report_detail),path('api/counter/report/<uuid:batch_id>/file/',report_file),path('api/counter/<str:booking_id>/tickets/',booking_tickets),path('api/counter/ticket-batches/<uuid:batch_id>/qr/<int:page>/',ticket_qr),path('api/counter/ticket-batches/<uuid:batch_id>/generate/',generate_tickets),path('api/counter/ticket-batches/<uuid:batch_id>/pdf/',tickets_pdf),path('api/counter/ticket-batches/<uuid:batch_id>/email/',email_tickets),path('counter/',counter_page,name='counter-page'),path('api/counter/',counter_api),path('api/bulk-supplier-payments/',bulk_supplier_payments),path('api/bulk-receipts/',bulk_receipts),path('admin/',admin.site.urls),path('login/',auth.LoginView.as_view(template_name='registration/login.html')),path('logout/',auth.LogoutView.as_view()),path('management/',views.home),path('',public_root),path('',include('apps.online.urls')),path('api/state/',views.state),path('api/operations/',operations),path('api/copy-prices/',copy_prices),path('api/quote/',quote),path('api/media/<str:key>/',views.media)]
