from .audit import record
from django import forms
from django.contrib.admin.views.decorators import staff_member_required
from django.core.exceptions import PermissionDenied
from django.db import transaction,IntegrityError
from django.db.models import Q
from django.shortcuts import render,redirect,get_object_or_404
from .models import Product,Variant,Order,Campaign,Expense,DemoShipment
CONFIG={
 "products":(Product,["name","slug","category","description","seo_title","seo_description","size_guide","material","care","instagram_caption","active"],["name","category","active"],["name","category"],"محصولات"),
 "inventory":(Variant,["product","sku","color","size","price","cost","stock"],["sku","product","color","size","price","stock"],["sku","product__name"],"انبار"),
 "orders":(Order,[],["id","created","status","total"],[],"سفارش‌ها"),
 "campaigns":(Campaign,["label","owner","minimum_units","second_item","code","percent","fixed","category","product","minimum","usage_limit","once_per_customer","first_order","starts","ends","active"],["label","code","percent","fixed","starts","ends","active"],["label","code","category"],"کمپین‌ها"),
 "expenses":(Expense,["description","amount"],["description","amount","created"],["description"],"هزینه‌ها"),
 "shipments":(DemoShipment,["tracking"],["order","city","fee","tracking"],["tracking","city"],"ارسال آزمایشی"),
}
def require(user,model,action):
    if not user.has_perm(f"commerce.{action}_{model._meta.model_name}"): raise PermissionDenied
@staff_member_required
def operations(request,section):
    if section not in CONFIG: raise PermissionDenied
    model,fields,columns,search,title=CONFIG[section]
    require(request.user,model,"view")
    q=request.GET.get("q","").strip()[:100]
    qs=model.objects.order_by("-pk")
    if q and search:
        query=Q()
        for field in search: query|=Q(**{field+"__icontains":q})
        qs=qs.filter(query)
    if section=="inventory" and request.GET.get("low")=="1": qs=qs.filter(stock__lte=3)
    from django.core.paginator import Paginator
    page=Paginator(qs,30).get_page(request.GET.get("page"))
    rows=[(obj.pk,[getattr(obj,k) for k in columns]) for obj in page]
    return render(request,"commerce/operations.html",{"section":section,"title":title,"columns":[model._meta.get_field(k).verbose_name for k in columns],"rows":rows,"page":page,"q":q,"low":request.GET.get("low",""),"can_add":bool(fields) and section!="shipments" and request.user.has_perm(f"commerce.add_{model._meta.model_name}"),"can_edit":bool(fields) and request.user.has_perm(f"commerce.change_{model._meta.model_name}")})
@staff_member_required
def edit(request,section,pk=None):
    if section not in CONFIG: raise PermissionDenied
    model,fields,columns,search,title=CONFIG[section]
    if not fields or (section=="shipments" and pk is None): raise PermissionDenied
    require(request.user,model,"view")
    require(request.user,model,"change" if pk else "add")
    Form=forms.modelform_factory(model,fields=fields)
    def process():
        obj=get_object_or_404(model.objects.select_for_update() if request.method=="POST" else model,pk=pk) if pk else None
        form=Form(request.POST if request.method=="POST" else None,instance=obj)
        if request.method=="POST" and form.is_valid():
            if section=="campaigns" and form.cleaned_data["ends"]<=form.cleaned_data["starts"]:
                form.add_error("ends","زمان پایان باید بعد از شروع باشد.")
            else:
                try:
                    with transaction.atomic():
                        saved=form.save()
                        record(request.user,saved,created=pk is None,fields=form.changed_data)
                    return redirect("office-operations",section=section)
                except IntegrityError: form.add_error(None,"اطلاعات تکراری یا ناسازگار است.")
        return render(request,"commerce/operation_edit.html",{"form":form,"title":title,"section":section})
    if request.method=="POST":
        with transaction.atomic(): return process()
    return process()
