from django.contrib.admin.views.decorators import staff_member_required
from django.contrib.auth.decorators import permission_required
from django.db.models import Count,Sum,Q
from django.shortcuts import render
from .models import Campaign
@staff_member_required
@permission_required("commerce.view_campaign",raise_exception=True)
@permission_required("commerce.view_order",raise_exception=True)
def report(request):
    rows=Campaign.objects.annotate(uses=Count("order",filter=Q(order__status__in=["demo","processing","shipped","delivered"])),sales=Sum("order__total",filter=Q(order__status__in=["demo","processing","shipped","delivered"])),discounts=Sum("order__discount",filter=Q(order__status__in=["demo","processing","shipped","delivered"]))).order_by("-uses","pk")[:200]
    return render(request,"commerce/campaign_report.html",{"rows":rows})
