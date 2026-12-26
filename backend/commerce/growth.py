from django.utils import timezone
from django.db.models import Sum
from .models import Campaign,Order
def best_discount(user,lines,code):
    # Must be called inside the same transaction as order creation.
    now=timezone.now()
    best=(0,None)
    total=sum(v.price*q for v,q in lines)
    for c in Campaign.objects.select_for_update().filter(active=True,starts__lte=now,ends__gt=now).order_by("pk"):
        if c.code and c.code.upper()!=code.upper(): continue
        if total<c.minimum: continue
        used=Order.objects.filter(campaign=c)
        if c.usage_limit and used.count()>=c.usage_limit: continue
        if c.once_per_customer and used.filter(customer=user).exists(): continue
        if c.first_order and Order.objects.filter(customer=user).exists(): continue
        eligible=sum(v.price*q for v,q in lines if (not c.product_id or v.product_id==c.product_id) and (not c.category or v.product.category==c.category))
        discount=min(eligible,c.fixed if c.fixed else eligible*min(c.percent,90)//100)
        if discount>best[0]: best=(discount,c)
    return best
def loyalty_summary(user):
    orders=Order.objects.filter(customer=user,status="demo")
    total=orders.aggregate(v=Sum("total"))["v"] or 0
    points=total//100000
    return {"orders":orders.count(),"spend":total,"points":points,"tier":"Elite" if points>=100 else "Active" if points>=30 else "Essential"}
