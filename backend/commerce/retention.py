from datetime import timedelta
from uuid import uuid4
from django.utils import timezone
from django.db import transaction
from django.contrib.auth.decorators import login_required
from django.views.decorators.http import require_POST
from django.shortcuts import redirect
from .models import CartReminder,Notice
def touch(request):
    if request.user.is_authenticated:
        CartReminder.objects.update_or_create(user=request.user,defaults={"key":uuid4(),"pending":bool(request.session.get("basket"))})
@login_required(login_url="/login/")
@require_POST
def preference(request):
    CartReminder.objects.update_or_create(user=request.user,defaults={"enabled":request.POST.get("enabled")=="1","key":uuid4(),"pending":bool(request.session.get("basket"))})
    return redirect("/club/")
def scan_carts():
    now=timezone.now()
    count=0
    for pk in CartReminder.objects.filter(enabled=True,pending=True,updated__lte=now-timedelta(hours=24),updated__gte=now-timedelta(days=7)).values_list("pk",flat=True).iterator():
        with transaction.atomic():
            row=CartReminder.objects.select_for_update().get(pk=pk)
            if not row.enabled or not row.pending or not now-timedelta(days=7)<=row.updated<=now-timedelta(hours=24): continue
            _,created=Notice.objects.get_or_create(key="cart:"+str(row.key),defaults={"user":row.user,"title":"سبد خرید ناتمام","body":"اگر هنوز مایل به خرید هستید، سبد خود را بررسی کنید. قیمت و موجودی ممکن است تغییر کرده باشد."})
            row.pending=False
            row.save(update_fields=["pending"])
            count+=int(created)
    return count
