from django.urls import path
from . import views,cart,fulfillment,chat,richtext,inline_media,support,gift_views
from .weather import weather_api
from .work_counts import api as work_counts_api
urlpatterns=[path('online/gifts/',gift_views.counter,name='online-gift-counter'),path('online/gift-images/<int:key>/',gift_views.image,name='online-gift-image'),path('online/editor/upload-media/',inline_media.upload),path('online/inline-media/<str:key>/<str:extension>/',inline_media.serve),path('online/editor/upload/',richtext.upload,name='online-editor-upload'),path('online/inline-images/<str:key>/',richtext.image),path('api/public/chat/services/',chat.services,name='sunny-chat-services'),path('api/public/chat/ask/',chat.ask,name='sunny-chat-ask'),path('checkout/now/',cart.checkout,{'direct':True},name='online-buy-now-checkout'),path('cart/',cart.page,name='online-cart'),path('cart/checkout/',cart.checkout,name='online-cart-checkout'),path('cart/orders/<uuid:key>/',cart.order_page,name='online-cart-order'),path('cart/orders/<uuid:key>/status/',cart.status,name='online-cart-status'),path('services/<slug:slug>/prices/',cart.prices,name='online-prices'),path('services/<slug:slug>/add/',cart.add,name='online-cart-add'),path('online/staff/cart/<uuid:key>/',fulfillment.process,name='online-cart-process'),path('online/staff/tickets/<int:key>/',fulfillment.ticket_file,name='online-order-ticket'),path('api/public/weather/',weather_api,name='online-weather'),
 path('orders/lookup/',support.lookup,name='support-order-lookup'),
 path('api/pending-work/',work_counts_api,name='pending-work-counts'),
 path('help/complaints/',support.complaints,name='support-complaints'),
 path('contact/',support.contact,name='support-contact'),
 path('online/support/',support.queue,name='support-queue'),
 path('online/support/<uuid:key>/',support.process,name='support-process'),
 path('online/support/<uuid:key>/conversation/',support.conversation,name='support-conversation'),
 path('discover/',views.homepage,name='online-home'),
 path('services/',views.services,name='online-services'),
 path('services/<slug:slug>/',views.detail,name='online-service'),
 path('services/<slug:slug>/book/',views.checkout,name='online-checkout'),
 path('stories/',views.articles,name='online-articles'),
 path('stories/<slug:slug>/',views.detail,{'kind':'article'},name='online-article'),
 path('online/content/<str:kind>/<int:key>/',views.image,name='online-image'),
 path('online/orders/<uuid:key>/',views.order_page,name='online-order'),
 path('online/orders/<uuid:key>/status/',views.status,name='online-status'),
 path('online/staff/',views.queue,name='online-queue'),
]
