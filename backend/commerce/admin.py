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
    readonly_fields=("customer","created","status","subtotal","discount","total")
    def has_add_permission(self,request): return False
    def has_delete_permission(self,request,obj=None): return False
@admin.register(OrderLine)
class LineAdmin(admin.ModelAdmin):
    readonly_fields=("order","variant","quantity","unit_price","unit_cost")
    def has_add_permission(self,request): return False
    def has_delete_permission(self,request,obj=None): return False
admin.site.register([Variant,Campaign,Expense])
