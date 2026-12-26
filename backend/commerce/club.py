import secrets
from django.contrib.auth.decorators import login_required
from django.contrib.admin.views.decorators import staff_member_required
from django.contrib.auth.decorators import permission_required
from django.db import transaction
from django.db.models import Sum,Count,Max
from django.utils import timezone
from datetime import timedelta
from .models import CartReminder
from django.shortcuts import render,redirect
from django.views.decorators.http import require_POST
from .models import ClubProfile,DemoCredit,Order
from .growth import loyalty_summary
def profile(user):
    return ClubProfile.objects.get_or_create(user=user,defaults={"referral_code":secrets.token_hex(10).upper()})[0]
@login_required(login_url="/login/")
def account(request):
    p=profile(request.user)
    credits=DemoCredit.objects.filter(user=request.user)
    return render(request,"commerce/club.html",{"reminders":CartReminder.objects.filter(user=request.user,enabled=True).exists(),"profile":p,"summary":loyalty_summary(request.user),"orders":Order.objects.filter(customer=request.user).order_by("-created")[:50],"balance":credits.aggregate(v=Sum("amount"))["v"] or 0,"credits":credits.order_by("-created")[:50]})
@login_required(login_url="/login/")
@require_POST
def referral(request):
    p=profile(request.user)
    code=request.POST.get("code","").strip().upper()
    with transaction.atomic():
        p=ClubProfile.objects.select_for_update().get(pk=p.pk)
        other=ClubProfile.objects.filter(referral_code=code).exclude(user=request.user).first()
        # Attribution only, no automatic financial reward.
        if other and not p.referred_by_id and not Order.objects.filter(customer=request.user).exists():
            p.referred_by=other.user
            p.save(update_fields=["referred_by"])
    return redirect("/club/")
def award_demo(order):
    if order.status=="demo" and order.total>=100:
        DemoCredit.objects.get_or_create(order=order,defaults={"user":order.customer,"amount":order.total//100,"reason":"اعتبار آزمایشی یک درصد سفارش"})
@staff_member_required
@permission_required("commerce.view_order",raise_exception=True)
def crm(request):
    rows=Order.objects.filter(status__in=["demo","processing","shipped","delivered"]).values("customer__username").annotate(spend=Sum("total"),count=Count("id"),last=Max("created")).order_by("-spend")[:200]
    rows=list(rows)
    for r in rows:
        r["segment"]="غیرفعال" if r["last"]<timezone.now()-timedelta(days=60) else "وفادار" if r["count"]>=3 else "جدید یا فعال"
    return render(request,"commerce/crm.html",{"rows":rows})
