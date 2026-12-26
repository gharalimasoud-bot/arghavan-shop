from django.shortcuts import render,get_object_or_404,redirect
from django.views.decorators.http import require_POST
from django.contrib.auth.decorators import login_required
from django.utils import timezone
from django.db import transaction
from .models import Product,Variant,Campaign,Order,OrderLine
def storefront(request):
    return render(request,"commerce/shop.html",{"products":Product.objects.filter(active=True).prefetch_related("variants")})
def product(request,pk):
    return render(request,"commerce/product.html",{"product":get_object_or_404(Product,pk=pk,active=True)})
def basket(request):
    rows=[]
    for k,q in request.session.get("basket",{}).items():
        v=Variant.objects.filter(pk=k,product__active=True).select_related("product").first()
        if v: rows.append((v,q,v.price*q))
    return render(request,"commerce/cart.html",{"rows":rows,"total":sum(r[2] for r in rows)})
@require_POST
def add(request):
    v=get_object_or_404(Variant,pk=request.POST.get("variant"),product__active=True)
    b=request.session.get("basket",{})
    k=str(v.pk)
    if b.get(k,0)<min(v.stock,100): b[k]=b.get(k,0)+1
    request.session["basket"]=b
    return redirect("/cart/")
@require_POST
def remove(request):
    b=request.session.get("basket",{})
    b.pop(request.POST.get("variant"),None)
    request.session["basket"]=b
    return redirect("/cart/")
@require_POST
@login_required(login_url="/login/")
def submit(request):
    b=request.session.get("basket",{})
    if not b: return redirect("/cart/")
    with transaction.atomic():
        vs={str(v.pk):v for v in Variant.objects.select_for_update().filter(pk__in=b,product__active=True).order_by("pk")}
        if any(k not in vs or q<1 or q>vs[k].stock for k,q in b.items()):
            return render(request,"commerce/result.html",{"message":"موجودی کافی نیست."},status=409)
        now=timezone.now()
        code=request.POST.get("code","").strip().upper()
        percent=max([0]+[c.percent for c in Campaign.objects.filter(active=True,starts__lte=now,ends__gt=now) if c.code in ("",code) and 1<=c.percent<=90])
        subtotal=sum(vs[k].price*q for k,q in b.items())
        discount=subtotal*percent//100
        o=Order.objects.create(customer=request.user,subtotal=subtotal,discount=discount,total=subtotal-discount)
        for k,q in b.items():
            v=vs[k]
            OrderLine.objects.create(order=o,variant=v,quantity=q,unit_price=v.price,unit_cost=v.cost)
            v.stock-=q
            v.save(update_fields=["stock"])
    request.session["basket"]={}
    return render(request,"commerce/result.html",{"message":f"سفارش آزمایشی {o.pk} ثبت شد."})
