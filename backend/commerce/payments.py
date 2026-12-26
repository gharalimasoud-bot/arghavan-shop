import uuid
from django import forms
from django.conf import settings
from django.contrib.auth.decorators import login_required
from django.db import transaction
from django.shortcuts import get_object_or_404,render,redirect
from .models import Order,DemoShipment,DemoPayment
class DeliveryForm(forms.Form):
    recipient=forms.CharField(max_length=120,label="نام گیرنده")
    phone=forms.RegexField(regex=r"^09[0-9]{9}$",label="موبایل")
    province=forms.CharField(max_length=80,label="استان")
    city=forms.CharField(max_length=80,label="شهر")
    address=forms.CharField(max_length=500,widget=forms.Textarea,label="آدرس")
    postal_code=forms.RegexField(regex=r"^[0-9]{10}$",label="کد پستی")
def shipping_fee(total):
    return 0 if settings.DEMO_FREE_SHIPPING_MIN and total>=settings.DEMO_FREE_SHIPPING_MIN else settings.DEMO_SHIPPING_FEE
@login_required(login_url="/login/")
def payment(request,pk):
    o=get_object_or_404(Order,pk=pk,customer=request.user,status="demo")
    receipt=DemoPayment.objects.filter(order=o).first()
    form=DeliveryForm(request.POST if request.method=="POST" else None)
    if request.method=="POST" and form.is_valid() and not receipt:
        with transaction.atomic():
            o=get_object_or_404(Order.objects.select_for_update(),pk=o.pk,customer=request.user,status="demo")
            receipt=DemoPayment.objects.filter(order=o).first()
            if not receipt:
                fee=shipping_fee(o.total)
                DemoShipment.objects.create(order=o,fee=fee,**form.cleaned_data)
                DemoPayment.objects.create(order=o,reference=uuid.uuid4(),amount=o.total+fee)
        return redirect("demo-payment",pk=o.pk)
    return render(request,"commerce/payment.html",{"order":o,"receipt":receipt,"form":form,"fee":shipping_fee(o.total)})
