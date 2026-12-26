from django.test import TestCase
from django.contrib.auth import get_user_model
from django.utils import timezone
from datetime import timedelta
from .models import Product,Variant,Campaign,Order
class CheckoutTests(TestCase):
    def setUp(self):
        self.p=Product.objects.create(name="Leg",slug="leg",category="sport")
        self.v=Variant.objects.create(product=self.p,sku="L-M",color="plum",size="M",price=100000,cost=60000,stock=2)
        self.u=get_user_model().objects.create_user(username="tester",password="test-password")
    def buy(self,q=1,code=""):
        return self.client.post("/api/checkout/",{"items":[{"variant":self.v.pk,"quantity":q}],"code":code},content_type="application/json")
    def test_auth(self):
        self.assertEqual(self.buy().status_code,401)
    def test_checkout(self):
        self.client.force_login(self.u)
        now=timezone.now()
        Campaign.objects.create(code="TEST",percent=10,starts=now-timedelta(days=1),ends=now+timedelta(days=1))
        r=self.buy(code="TEST")
        self.assertEqual(r.status_code,201)
        self.assertEqual(r.json()["total"],90000)
        self.v.refresh_from_db()
        self.assertEqual(self.v.stock,1)
        self.assertEqual(self.buy(2).status_code,409)
        self.assertEqual(Order.objects.count(),1)
    def test_catalog(self):
        self.assertEqual(self.client.get("/api/catalog/").json()["products"][0]["variants"][0]["stock"],2)
