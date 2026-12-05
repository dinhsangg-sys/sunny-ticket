"""A local-browser customer screen. Payment confirmation stays in SePay's API."""
from django.contrib.auth.decorators import login_required
from django.http import HttpResponseForbidden
from django.shortcuts import render
from django.views.decorators.cache import never_cache
from django.views.decorators.http import require_GET
from .counter import permitted


@login_required
@never_cache
@require_GET
def page(request):
    if not permitted(request.user,'view'):
        return HttpResponseForbidden('Chưa có quyền mở màn hình khách tại quầy.')
    response=render(request,'customer_screen.html')
    response['Referrer-Policy']='no-referrer'
    return response
