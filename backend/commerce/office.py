import json
from datetime import timedelta
from django.utils import timezone
from django.db.models.functions import TruncDate
from io import BytesIO
from uuid import uuid4
from PIL import Image,ImageOps
from django.core.files.base import ContentFile
from django.core.files.storage import default_storage
from django.conf import settings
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
    today=timezone.localdate()
    days=[today-timedelta(days=i) for i in range(13,-1,-1)]
    daily={r["day"]:r["value"] for r in orders.filter(created__date__gte=days[0],created__date__lte=today).annotate(day=TruncDate("created")).values("day").annotate(value=Sum("total"))}
    peak=max([1]+list(daily.values()))
    chart=[{"day":d.strftime("%m/%d"),"value":daily.get(d,0),"height":daily.get(d,0)*100//peak} for d in days]
    return render(request,"commerce/office.html",{"chart":chart,"sales":sales,"cost":cost,"expenses":expenses,"profit":sales-cost-expenses,"count":orders.count(),"stock":Variant.objects.aggregate(v=Sum("stock"))["v"] or 0,"orders":orders.order_by("-created")[:20],"low":Variant.objects.filter(stock__lte=3).select_related("product")[:30]})
@staff_member_required
@permission_required("commerce.add_product",raise_exception=True)
@permission_required("commerce.add_variant",raise_exception=True)
def ai_import(request):
    message=""
    preview=None
    raw=""
    saved_image=None
    if request.method=="POST":
        try:
            raw=request.POST.get("payload","")
            if len(raw)>100000: raise ValueError("JSON too large")
            d=json.loads(raw)
            rows=d["variants"]
            if not isinstance(rows,list) or not 1<=len(rows)<=100: raise ValueError("invalid variants")
            if request.POST.get("action")=="preview":
                preview=d
                return render(request,"commerce/import.html",{"message":"پیش‌نمایش؛ هنوز ذخیره نشده است.","preview":preview,"raw":raw})
            upload=request.FILES.get("image")
            image_data=None
            if upload:
                if upload.size>5*1024*1024: raise ValueError("image too large")
                with Image.open(upload) as im:
                    if im.format not in ("JPEG","PNG","WEBP") or im.width*im.height>20000000: raise ValueError("invalid image")
                    im=ImageOps.exif_transpose(im).convert("RGB")
                    im.thumbnail((1600,1600))
                    buf=BytesIO(); im.save(buf,format="JPEG",quality=85)
                    image_data=buf.getvalue()
            with transaction.atomic():
                p=Product(name=d["name"],slug=d["slug"],category=d["category"],description=d.get("description",""),active=False)
                if image_data:
                    saved_image=default_storage.save("products/"+uuid4().hex+".jpg",ContentFile(image_data))
                    p.image=settings.MEDIA_URL+saved_image
                p.full_clean()
                p.save()
                for r in rows:
                    for k in ("price","cost","stock"):
                        if type(r[k]) is not int or not 0<=r[k]<=1000000000: raise ValueError("invalid numeric field")
                    v=Variant(product=p,sku=r["sku"],color=r["color"],size=r["size"],price=r["price"],cost=r["cost"],stock=r["stock"])
                    v.full_clean()
                    v.save()
            message="پیش‌نویس محصول ثبت شد؛ انتشار از پنل مدیریت."
        except (ValueError,TypeError,KeyError,AttributeError,ValidationError,IntegrityError,OSError,Image.DecompressionBombError):
            if saved_image: default_storage.delete(saved_image)
            message="JSON نامعتبر یا SKU تکراری؛ هیچ محصولی ثبت نشد."
    return render(request,"commerce/import.html",{"message":message,"preview":preview,"raw":raw})
