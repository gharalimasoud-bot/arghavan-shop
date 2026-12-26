from .audit import record
from django.contrib.admin.views.decorators import staff_member_required
from django.contrib.auth.decorators import permission_required,login_required
from django.db import transaction
from django.db.models import F
from django.shortcuts import get_object_or_404,render,redirect
from django.http import HttpResponseBadRequest
from .models import Order,Variant,DemoCredit,DemoPayment,Notice
TRANSITIONS={"demo":("processing","cancelled"),"processing":("shipped","cancelled"),"shipped":("delivered",),"delivered":("returned",)}
@staff_member_required
@permission_required("commerce.view_order",raise_exception=True)
@permission_required("commerce.change_order",raise_exception=True)
def manage_order(request,pk):
    if request.method=="POST":
        target=request.POST.get("status")
        with transaction.atomic():
            o=get_object_or_404(Order.objects.select_for_update(),pk=pk)
            if target not in TRANSITIONS.get(o.status,()): return HttpResponseBadRequest("Invalid transition")
            if target=="processing" and not DemoPayment.objects.filter(order=o).exists(): return HttpResponseBadRequest("Demo receipt required")
            if target in ("cancelled","returned"):
                for line in o.lines.order_by("variant_id"):
                    Variant.objects.filter(pk=line.variant_id).update(stock=F("stock")+line.quantity)
                DemoCredit.objects.filter(order=o).update(amount=0,reason="اعتبار لغو یا مرجوعی آزمایشی")
            o.status=target
            o.save(update_fields=["status"])
            record(request.user,o,fields=["status:"+target])
            Notice.objects.get_or_create(key=f"order:{o.pk}:{target}",defaults={"user":o.customer,"title":"وضعیت سفارش","body":f"سفارش {o.pk}: {target}"})
        return redirect("office-order",pk=pk)
    o=get_object_or_404(Order,pk=pk)
    return render(request,"commerce/order_detail.html",{"order":o,"targets":TRANSITIONS.get(o.status,()),"staff":True})
@login_required(login_url="/login/")
def invoice(request,pk):
    o=get_object_or_404(Order,pk=pk,customer=request.user)
    return render(request,"commerce/order_detail.html",{"order":o,"staff":False})
