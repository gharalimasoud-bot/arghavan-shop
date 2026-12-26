from django.test import TestCase
from django.contrib.auth import get_user_model
from .models import Product,Variant,Order,DemoCredit,DemoPayment
class ReleaseFlowTests(TestCase):
    def test_full_flow(self):
        U=get_user_model()
        buyer=U.objects.create_user(username="buyer")
        manager=U.objects.create_superuser(username="manager",password="test")
        p=Product.objects.create(name="Leg",slug="leg",category="leg")
        v=Variant.objects.create(product=p,sku="LEG",color="plum",size="M",price=100000,cost=60000,stock=2)
        self.client.force_login(buyer)
        self.assertContains(self.client.get("/?q=Leg"),"Leg")
        self.assertEqual(self.client.get("/p/leg/").status_code,200)
        self.assertEqual(self.client.post("/cart/add/",{"variant":"bad"}).status_code,400)
        self.client.post("/cart/add/",{"variant":v.pk})
        self.client.post("/cart/submit/")
        o=Order.objects.get()
        self.client.post(f"/payment/demo/{o.pk}/",{"recipient":"Demo","phone":"09123456789","province":"Demo","city":"Demo","address":"Demo only","postal_code":"1234567890"})
        self.assertTrue(DemoPayment.objects.filter(order=o).exists())
        self.assertEqual(self.client.get(f"/invoice/{o.pk}/").status_code,200)
        self.client.force_login(manager)
        for status in ("processing","shipped","delivered","returned"):
            self.assertEqual(self.client.post(f"/office/order/{o.pk}/",{"status":status}).status_code,302)
        o.refresh_from_db();v.refresh_from_db()
        self.assertEqual(o.status,"returned")
        self.assertEqual(v.stock,2)
        self.assertEqual(DemoCredit.objects.get(order=o).amount,0)
        self.assertEqual(self.client.get("/office/finance/?format=csv").status_code,200)
        self.assertEqual(self.client.get("/office/audit/").status_code,200)
