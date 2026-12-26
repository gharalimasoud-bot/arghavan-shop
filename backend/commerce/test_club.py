from django.test import TestCase
from django.contrib.auth import get_user_model
from .models import Order,DemoCredit
from .club import profile,award_demo
class ClubTests(TestCase):
    def setUp(self):
        U=get_user_model()
        self.a=U.objects.create_user(username="a")
        self.b=U.objects.create_user(username="b")
    def test_credit_idempotent(self):
        o=Order.objects.create(customer=self.a,subtotal=100000,discount=0,total=100000)
        award_demo(o)
        award_demo(o)
        self.assertEqual(DemoCredit.objects.get(order=o).amount,1000)
        self.assertEqual(DemoCredit.objects.count(),1)
    def test_referral(self):
        self.client.force_login(self.a)
        self.client.post("/club/referral/",{"code":profile(self.b).referral_code})
        self.assertEqual(profile(self.a).referred_by,self.b)
    def test_crm_denied(self):
        self.client.force_login(self.a)
        self.assertEqual(self.client.get("/office/crm/").status_code,302)
