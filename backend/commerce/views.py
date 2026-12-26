import json
from uuid import UUID
from .idempotency import claim
from django.http import JsonResponse
from django.views.decorators.http import require_GET,require_POST
from django.db import transaction
from django.utils import timezone
from .notices import order_notice
from .club import award_demo
from .growth import best_discount
from .models import Product,Variant,Campaign,Order,OrderLine
@require_GET
def catalog(request):
    return JsonResponse({"products":[{"id":p.id,"name":p.name,"slug":p.slug,"category":p.category,"description":p.description,"image":p.image,"variants":list(p.variants.values("id","sku","color","size","price","stock"))} for p in Product.objects.filter(active=True).prefetch_related("variants")]})
@require_POST
def checkout(request):
    if not request.user.is_authenticated:
        return JsonResponse({"error":"authentication required"},status=401)
    try:
        data=json.loads(request.body)
        rows=data["items"]
        if not isinstance(rows,list) or not 1<=len(rows)<=50: raise ValueError()
        counts={}
        for row in rows:
            i,q=row["variant"],row["quantity"]
            if type(i) is not int or type(q) is not int or not 1<=q<=100: raise ValueError()
            counts[i]=counts.get(i,0)+q
            if counts[i]>100: raise ValueError()
        code=data.get("code","").strip().upper()
        raw=request.headers.get("Idempotency-Key")
        key=UUID(raw) if raw else None
    except (ValueError,TypeError,KeyError,AttributeError):
        return JsonResponse({"error":"invalid cart"},status=400)
    with transaction.atomic():
        token,conflict=claim(request.user,key,counts,code)
        if conflict: return JsonResponse({"error":"idempotency conflict"},status=409)
        if token and token.order_id: return JsonResponse({"id":token.order_id,"total":token.order.total,"status":"demo"},status=200)
        variants={v.pk:v for v in Variant.objects.select_for_update().filter(pk__in=counts,product__active=True).order_by("pk")}
        if any(i not in variants or variants[i].stock<q for i,q in counts.items()):
            return JsonResponse({"error":"stock unavailable"},status=409)
        now=timezone.now()
        subtotal=sum(variants[i].price*q for i,q in counts.items())
        discount,campaign=best_discount(request.user,[(variants[i],q) for i,q in counts.items()],code)
        order=Order.objects.create(customer=request.user,campaign=campaign,subtotal=subtotal,discount=discount,total=subtotal-discount)
        for i,q in counts.items():
            v=variants[i]
            OrderLine.objects.create(order=order,variant=v,quantity=q,unit_price=v.price,unit_cost=v.cost)
            v.stock-=q
            v.save(update_fields=["stock"])
        award_demo(order)
        order_notice(order)
        if token:
            token.order=order
            token.save(update_fields=["order"])
    return JsonResponse({"id":order.pk,"total":order.total,"status":"demo"},status=201)
