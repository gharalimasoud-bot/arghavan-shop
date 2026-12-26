from django.test import TestCase
from django.contrib.auth import get_user_model
from .models import Product,Variant,Order,OrderLine,DemoCredit
class LifecycleTests(TestCase):
    def test_cancel_once(self):
        u=get_user_model().objects.create_superuser(username="manager",password="test")
        p=Product.objects.create(name="Leg",slug="leg",category="leg")
        v=Variant.objects.create(product=p,sku="A",color="a",size="M",price=100,cost=50,stock=0)
        o=Order.objects.create(customer=u,subtotal=100,discount=0,total=100)
        OrderLine.objects.create(order=o,variant=v,quantity=1,unit_price=100,unit_cost=50)
        DemoCredit.objects.create(user=u,order=o,amount=1,reason="demo")
        self.client.force_login(u)
        url=f"/office/order/{o.pk}/"
        self.assertEqual(self.client.post(url,{"status":"cancelled"}).status_code,302)
        self.assertEqual(self.client.post(url,{"status":"cancelled"}).status_code,400)
        v.refresh_from_db()
        self.assertEqual(v.stock,1)
        self.assertEqual(DemoCredit.objects.get(order=o).amount,0)
