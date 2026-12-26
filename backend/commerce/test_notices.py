from django.test import TestCase
from django.contrib.auth import get_user_model
from .models import Product,Variant,ProductWatch,Notice,Order
from .notices import scan_watches,order_notice
class NoticeTests(TestCase):
    def setUp(self):
        U=get_user_model()
        self.u=U.objects.create_user(username="buyer")
        self.other=U.objects.create_user(username="other")
        p=Product.objects.create(name="Leg",slug="leg",category="leg")
        self.v=Variant.objects.create(product=p,sku="A",color="plum",size="M",price=100,cost=50,stock=0)
    def test_watch(self):
        ProductWatch.objects.create(user=self.u,variant=self.v,last_price=100,last_stock=0)
        self.v.price=90
        self.v.stock=1
        self.v.save()
        self.assertEqual(scan_watches(),2)
        self.assertEqual(scan_watches(),0)
        self.assertEqual(Notice.objects.filter(user=self.u).count(),2)
    def test_order_notice(self):
        o=Order.objects.create(customer=self.u,subtotal=100,discount=0,total=100)
        order_notice(o)
        order_notice(o)
        self.assertEqual(Notice.objects.count(),1)
        self.client.force_login(self.other)
        self.client.post("/notices/read/",{"id":Notice.objects.get().pk})
        self.assertFalse(Notice.objects.get().read)
