from django.test import TestCase,override_settings
from django.contrib.auth import get_user_model
from .models import Order,DemoPayment,DemoShipment
class PaymentTests(TestCase):
    @override_settings(DEMO_SHIPPING_FEE=20000,DEMO_FREE_SHIPPING_MIN=0)
    def test_receipt(self):
        U=get_user_model()
        u=U.objects.create_user(username="buyer")
        other=U.objects.create_user(username="other")
        o=Order.objects.create(customer=u,subtotal=100000,discount=0,total=100000)
        url=f"/payment/demo/{o.pk}/"
        self.client.force_login(other)
        self.assertEqual(self.client.get(url).status_code,404)
        self.client.force_login(u)
        data={"recipient":"Demo","phone":"09123456789","province":"Demo","city":"Demo","address":"Demo","postal_code":"1234567890"}
        self.client.post(url,data)
        self.client.post(url,data)
        self.assertEqual(DemoPayment.objects.get(order=o).amount,120000)
        self.assertEqual(DemoShipment.objects.count(),1)
        self.assertEqual(DemoPayment.objects.count(),1)
