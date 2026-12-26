import json
from uuid import UUID,uuid4
from .idempotency import claim
from .retention import touch
from django.urls import reverse
from django.conf import settings
from .seo import canonical
from django.shortcuts import render,get_object_or_404,redirect
from django.views.decorators.http import require_POST
from django.contrib.auth.decorators import login_required
from django.utils import timezone
from django.db import transaction
from django.db.models import Min, Q
from .notices import order_notice
from .club import award_demo
from .growth import best_discount
from .models import Product,Variant,Campaign,Order,OrderLine
def storefront(request):
    products=Product.objects.filter(active=True)
    categories=list(products.order_by("category").values_list("category",flat=True).distinct())
    q=request.GET.get("q","").strip()[:100]
    category=request.GET.get("category","").strip()[:100]
    if q: products=products.filter(Q(name__icontains=q)|Q(description__icontains=q))
    if category: products=products.filter(category=category)
    products=products.annotate(from_price=Min("variants__price",filter=Q(variants__stock__gt=0))).order_by("name","pk")
    return render(request,"commerce/shop.html",{"products":products,"categories":categories,"q":q,"category":category,"canonical_url":canonical(request,"/"),"indexable":not(q or category)})
def product(request,pk):
    p=get_object_or_404(Product,pk=pk,active=True)
    return redirect("product-slug",slug=p.slug,permanent=True)
def product_slug(request,slug):
    p=get_object_or_404(Product,slug=slug,active=True)
    url=canonical(request,reverse("product-slug",kwargs={"slug":p.slug}))
    data={"@context":"https://schema.org","@type":"Product","name":p.name,"description":p.description,"url":url,"category":p.category}
    if p.image: data["image"]=canonical(request,p.image) if p.image.startswith("/") else p.image
    # Demo prices and inventory are not advertised as real commercial offers.
    structured=json.dumps(data,ensure_ascii=False).replace("<","\\u003c").replace(">","\\u003e").replace("&","\\u0026")
    return render(request,"commerce/product.html",{"product":p,"canonical_url":url,"indexable":True,"structured":structured})
def basket(request):
    request.session.setdefault("checkout_key",str(uuid4()))
    rows=[]
    for k,q in request.session.get("basket",{}).items():
        v=Variant.objects.filter(pk=k,product__active=True).select_related("product").first()
        if v: rows.append((v,q,v.price*q))
    return render(request,"commerce/cart.html",{"checkout_key":request.session["checkout_key"],"rows":rows,"total":sum(r[2] for r in rows)})
@require_POST
def add(request):
    try:
        variant_id=int(request.POST.get("variant",""))
        if not 1<=variant_id<=9223372036854775807: raise ValueError
    except (ValueError,TypeError):
        return render(request,"commerce/result.html",{"message":"شناسه کالا نامعتبر است."},status=400)
    v=get_object_or_404(Variant,pk=variant_id,product__active=True)
    b=request.session.get("basket",{})
    k=str(v.pk)
    if b.get(k,0)<min(v.stock,100): b[k]=b.get(k,0)+1
    request.session["basket"]=b
    touch(request)
    request.session["checkout_key"]=str(uuid4())
    return redirect("/cart/")
@require_POST
def remove(request):
    b=request.session.get("basket",{})
    b.pop(request.POST.get("variant"),None)
    request.session["basket"]=b
    request.session["checkout_key"]=str(uuid4())
    touch(request)
    return redirect("/cart/")
@require_POST
@login_required(login_url="/login/")
def submit(request):
    b=request.session.get("basket",{})
    if not b: return redirect("/cart/")
    code=request.POST.get("code","").strip().upper()
    try:
        key=UUID(request.POST.get("checkout_key") or request.session.get("checkout_key") or str(uuid4()))
    except ValueError:
        return render(request,"commerce/result.html",{"message":"درخواست نامعتبر است."},status=400)
    with transaction.atomic():
        token,conflict=claim(request.user,key,b,code)
        if conflict: return render(request,"commerce/result.html",{"message":"سبد تغییر کرده است."},status=409)
        if token.order_id: return redirect("demo-payment",pk=token.order_id)
        vs={str(v.pk):v for v in Variant.objects.select_for_update().filter(pk__in=b,product__active=True).order_by("pk")}
        if any(k not in vs or q<1 or q>vs[k].stock for k,q in b.items()):
            return render(request,"commerce/result.html",{"message":"موجودی کافی نیست."},status=409)
        now=timezone.now()
        code=request.POST.get("code","").strip().upper()
        subtotal=sum(vs[k].price*q for k,q in b.items())
        discount,campaign=best_discount(request.user,[(vs[k],q) for k,q in b.items()],code)
        o=Order.objects.create(customer=request.user,campaign=campaign,subtotal=subtotal,discount=discount,total=subtotal-discount)
        for k,q in b.items():
            v=vs[k]
            OrderLine.objects.create(order=o,variant=v,quantity=q,unit_price=v.price,unit_cost=v.cost)
            v.stock-=q
            v.save(update_fields=["stock"])
        award_demo(o)
        order_notice(o)
        token.order=o
        token.save(update_fields=["order"])
    request.session["basket"]={}
    touch(request)
    request.session.pop("checkout_key",None)
    return redirect("demo-payment",pk=o.pk)
