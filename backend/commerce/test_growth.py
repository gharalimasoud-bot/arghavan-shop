from django.test import TestCase
from django.contrib.auth import get_user_model
from django.utils import timezone
from datetime import timedelta
from .models import Product,Variant,Campaign,Order
from .growth import best_discount,loyalty_summary
class GrowthTests(TestCase):
    def setUp(self):
        self.u=get_user_model().objects.create_user(username="growth")
        self.p=Product.objects.create(name="Leg",slug="leg",category="leg")
        self.v=Variant.objects.create(product=self.p,sku="A",color="plum",size="M",price=100000,cost=50000,stock=10)
        self.p2=Product.objects.create(name="Top",slug="top",category="top")
        self.v2=Variant.objects.create(product=self.p2,sku="B",color="plum",size="M",price=200000,cost=100000,stock=10)
    def campaign(self,**kw):
        now=timezone.now()
        d=dict(code="TEST",percent=20,starts=now-timedelta(days=1),ends=now+timedelta(days=1))
        d.update(kw)
        return Campaign.objects.create(**d)
    def test_scope(self):
        self.campaign(category="leg")
        self.assertEqual(best_discount(self.u,[(self.v,1),(self.v2,1)],"TEST")[0],20000)
    def test_fixed_cap(self):
        self.campaign(product=self.p,fixed=500000)
        self.assertEqual(best_discount(self.u,[(self.v,1)],"TEST")[0],100000)
    def test_expired(self):
        self.campaign(ends=timezone.now()-timedelta(seconds=1))
        self.assertEqual(best_discount(self.u,[(self.v,1)],"TEST")[0],0)
    def test_usage(self):
        c=self.campaign(usage_limit=1)
        Order.objects.create(customer=self.u,campaign=c,subtotal=100000,discount=20000,total=80000)
        self.assertEqual(best_discount(self.u,[(self.v,1)],"TEST")[0],0)
    def test_loyalty(self):
        Order.objects.create(customer=self.u,subtotal=3000000,discount=0,total=3000000)
        self.assertEqual(loyalty_summary(self.u)["tier"],"Active")
