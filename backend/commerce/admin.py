from django.contrib import admin
from .models import Product,Variant,Campaign,Order,OrderLine,Expense
class VariantInline(admin.TabularInline):
    model=Variant
    extra=0
@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display=("name","category","active")
    search_fields=("name","slug")
    inlines=[VariantInline]
@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display=("id","customer","created","status","total")
    readonly_fields=("customer","created","status","subtotal","discount","total","campaign")
    def has_add_permission(self,request): return False
    def has_delete_permission(self,request,obj=None): return False
@admin.register(OrderLine)
class LineAdmin(admin.ModelAdmin):
    readonly_fields=("order","variant","quantity","unit_price","unit_cost")
    def has_add_permission(self,request): return False
    def has_delete_permission(self,request,obj=None): return False
@admin.register(Campaign)
class CampaignAdmin(admin.ModelAdmin):
    list_display=("code","percent","fixed","category","starts","ends","active","usage_limit")
    list_filter=("active","category","first_order","once_per_customer")
    search_fields=("code",)
admin.site.register([Variant,Expense])

from .models import DemoPayment,DemoShipment
@admin.register(DemoPayment)
class DemoPaymentAdmin(admin.ModelAdmin):
    list_display=("order","reference","amount","created")
    def has_add_permission(self,request): return False
    def has_change_permission(self,request,obj=None): return False
    def has_delete_permission(self,request,obj=None): return False
@admin.register(DemoShipment)
class DemoShipmentAdmin(admin.ModelAdmin):
    list_display=("order","city","fee","tracking")
    readonly_fields=("order","recipient","phone","province","city","address","postal_code","fee")
    def has_add_permission(self,request): return False
    def has_delete_permission(self,request,obj=None): return False
