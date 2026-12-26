import json
from django.contrib.admin.views.decorators import staff_member_required
from django.contrib.auth.decorators import permission_required
from django.db import transaction, IntegrityError
from django.db.models import Sum,F
from django.core.exceptions import ValidationError
from django.shortcuts import render
from .models import Product,Variant,Order,OrderLine,Expense,Campaign
@staff_member_required
@permission_required("commerce.view_order",raise_exception=True)
@permission_required("commerce.view_expense",raise_exception=True)
@permission_required("commerce.view_variant",raise_exception=True)
def dashboard(request):
    orders=Order.objects.filter(status="demo")
    sales=orders.aggregate(v=Sum("total"))["v"] or 0
    cost=OrderLine.objects.filter(order__in=orders).aggregate(v=Sum(F("unit_cost")*F("quantity")))["v"] or 0
    expenses=Expense.objects.aggregate(v=Sum("amount"))["v"] or 0
    return render(request,"commerce/office.html",{"sales":sales,"cost":cost,"expenses":expenses,"profit":sales-cost-expenses,"count":orders.count(),"stock":Variant.objects.aggregate(v=Sum("stock"))["v"] or 0,"orders":orders.order_by("-created")[:20],"low":Variant.objects.filter(stock__lte=3).select_related("product")[:30]})
@staff_member_required
@permission_required("commerce.add_product",raise_exception=True)
@permission_required("commerce.add_variant",raise_exception=True)
def ai_import(request):
    message=""
    if request.method=="POST":
        try:
            raw=request.POST.get("payload","")
            if len(raw)>100000: raise ValueError("JSON too large")
            d=json.loads(raw)
            rows=d["variants"]
            if not isinstance(rows,list) or not 1<=len(rows)<=100: raise ValueError("invalid variants")
            with transaction.atomic():
                p=Product(name=d["name"],slug=d["slug"],category=d["category"],description=d.get("description",""),active=False)
                p.full_clean()
                p.save()
                for r in rows:
                    for k in ("price","cost","stock"):
                        if type(r[k]) is not int or not 0<=r[k]<=1000000000: raise ValueError("invalid numeric field")
                    v=Variant(product=p,sku=r["sku"],color=r["color"],size=r["size"],price=r["price"],cost=r["cost"],stock=r["stock"])
                    v.full_clean()
                    v.save()
            message="پیش‌نویس محصول ثبت شد؛ انتشار از پنل مدیریت."
        except (ValueError,TypeError,KeyError,AttributeError,ValidationError,IntegrityError):
            message="JSON نامعتبر یا SKU تکراری؛ هیچ محصولی ثبت نشد."
    return render(request,"commerce/import.html",{"message":message})
