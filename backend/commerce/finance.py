import csv
from datetime import timedelta
from django.utils import timezone
from django.contrib.admin.views.decorators import staff_member_required
from django.contrib.auth.decorators import permission_required
from django.db.models import Sum,F
from django.http import HttpResponse
from django.shortcuts import render
from .models import Order,OrderLine,Expense,Variant
@staff_member_required
@permission_required("commerce.view_order",raise_exception=True)
@permission_required("commerce.view_expense",raise_exception=True)
@permission_required("commerce.view_variant",raise_exception=True)
def finance(request):
    period=request.GET.get("period","30")
    days={"1":1,"30":30,"365":365}.get(period,30)
    start=timezone.localdate()-timedelta(days=days-1)
    orders=Order.objects.filter(created__date__gte=start,status__in=["demo","processing","shipped","delivered"])
    sales=orders.aggregate(v=Sum("total"))["v"] or 0
    cost=OrderLine.objects.filter(order__in=orders).aggregate(v=Sum(F("unit_cost")*F("quantity")))["v"] or 0
    expenses=Expense.objects.filter(created__date__gte=start).aggregate(v=Sum("amount"))["v"] or 0
    stock=Variant.objects.aggregate(v=Sum(F("stock")*F("cost")))["v"] or 0
    rows=[("فروش ثبت شده آزمایشی",sales),("بهای کالا",cost),("هزینه",expenses),("سود پس از هزینه",sales-cost-expenses),("ارزش فعلی موجودی",stock)]
    if request.GET.get("format")=="csv":
        response=HttpResponse(content_type="text/csv; charset=utf-8")
        response["Content-Disposition"]='attachment; filename="demo-finance.csv"'
        response.write("\ufeff")
        writer=csv.writer(response);writer.writerow(["metric","toman"]);writer.writerows(rows)
        return response
    return render(request,"commerce/finance.html",{"rows":rows,"period":str(days)})
