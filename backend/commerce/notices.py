from uuid import uuid4
from django.contrib.auth.decorators import login_required
from django.views.decorators.http import require_POST
from django.shortcuts import render,redirect,get_object_or_404
from django.db import transaction
from .models import Notice,ProductWatch,Variant
def order_notice(order):
    Notice.objects.get_or_create(key=f"order:{order.pk}:created",defaults={"user":order.customer,"title":"ثبت سفارش آزمایشی","body":f"سفارش شماره {order.pk} ثبت شد."})
@login_required(login_url="/login/")
def inbox(request):
    return render(request,"commerce/notices.html",{"notices":Notice.objects.filter(user=request.user).order_by("-created")[:100],"watches":ProductWatch.objects.filter(user=request.user).select_related("variant__product")})
@login_required(login_url="/login/")
@require_POST
def mark_read(request):
    Notice.objects.filter(user=request.user,pk=request.POST.get("id")).update(read=True)
    return redirect("/notices/")
@login_required(login_url="/login/")
@require_POST
def watch(request):
    v=get_object_or_404(Variant,pk=request.POST.get("variant"),product__active=True)
    if request.POST.get("action")=="remove":
        ProductWatch.objects.filter(user=request.user,variant=v).delete()
    else:
        ProductWatch.objects.get_or_create(user=request.user,variant=v,defaults={"last_price":v.price,"last_stock":v.stock})
    return redirect("/notices/")
def scan_watches():
    count=0
    for pk in ProductWatch.objects.values_list("pk",flat=True).iterator():
        with transaction.atomic():
            w=ProductWatch.objects.select_for_update().filter(pk=pk).first()
            if not w: continue
            v=Variant.objects.select_related("product").get(pk=w.variant_id)
            if not v.product.active: continue
            events=[]
            if v.stock>0 and w.last_stock==0: events.append(("موجود شد",f"{v.product.name} / {v.size} دوباره موجود است."))
            if v.price<w.last_price: events.append(("کاهش قیمت",f"{v.product.name} / {v.size}: {v.price} تومان"))
            for title,body in events:
                Notice.objects.create(user=w.user,key="watch:"+uuid4().hex,title=title,body=body)
                count+=1
            w.last_price=v.price
            w.last_stock=v.stock
            w.save(update_fields=["last_price","last_stock"])
    return count
