from django.test import TestCase
from django.contrib.auth import get_user_model
from .models import Order,Expense
class OfficeTests(TestCase):
    def test_dashboard(self):
        u=get_user_model().objects.create_superuser(username="boss",password="test-password")
        Order.objects.create(customer=u,subtotal=100000,discount=10000,total=90000)
        Expense.objects.create(description="test",amount=10000)
        self.client.force_login(u)
        r=self.client.get("/office/")
        self.assertEqual(r.status_code,200)
        self.assertEqual(r.context["sales"],90000)
        self.assertEqual(r.context["profit"],80000)
        self.assertEqual(len(r.context["chart"]),14)
    def test_customer_denied(self):
        u=get_user_model().objects.create_user(username="buyer")
        self.client.force_login(u)
        self.assertEqual(self.client.get("/office/").status_code,302)
