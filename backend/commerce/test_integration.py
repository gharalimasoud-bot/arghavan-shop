from django.test import TestCase
from django.contrib.auth import get_user_model
from .models import Product,Variant,Order,DemoCredit,Notice
class CheckoutIntegrationTests(TestCase):
    def setUp(self):
        self.u=get_user_model().objects.create_user(username="customer")
        self.client.force_login(self.u)
        p=Product.objects.create(name="Leg",slug="leg",category="leg")
        self.v=Variant.objects.create(product=p,sku="LEG-M",color="plum",size="M",price=100000,cost=60000,stock=1)
    def test_checkout_and_side_effects(self):
        self.client.post("/cart/add/",{"variant":self.v.pk})
        response=self.client.post("/cart/submit/")
        o=Order.objects.get(customer=self.u)
        self.assertRedirects(response,f"/payment/demo/{o.pk}/")
        self.v.refresh_from_db()
        self.assertEqual(self.v.stock,0)
        self.assertEqual(o.total,100000)
        self.assertEqual(o.lines.count(),1)
        self.assertEqual(DemoCredit.objects.get(order=o).amount,1000)
        self.assertEqual(Notice.objects.filter(user=self.u).count(),1)
        self.client.post("/cart/submit/")
        self.assertEqual(Order.objects.count(),1)
    def test_stale_stock(self):
        self.client.post("/cart/add/",{"variant":self.v.pk})
        Variant.objects.filter(pk=self.v.pk).update(stock=0)
        self.assertEqual(self.client.post("/cart/submit/").status_code,409)
        self.assertFalse(Order.objects.exists())
