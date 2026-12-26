from datetime import timedelta
from django.test import TestCase
from django.utils import timezone
from django.contrib.auth import get_user_model
from .models import Campaign,Product,Variant
from .growth import best_discount
class CampaignOptionsTests(TestCase):
    def test_second_item(self):
        u=get_user_model().objects.create_user(username="buyer")
        p=Product.objects.create(name="Leg",slug="leg",category="leg")
        a=Variant.objects.create(product=p,sku="A",color="a",size="M",price=100000,cost=50000,stock=5)
        b=Variant.objects.create(product=p,sku="B",color="b",size="M",price=200000,cost=50000,stock=5)
        now=timezone.now()
        kw=dict(code="",starts=now-timedelta(hours=1),ends=now+timedelta(hours=1))
        Campaign.objects.create(percent=5,**kw)
        c=Campaign.objects.create(percent=50,second_item=True,minimum_units=2,**kw)
        self.assertEqual(best_discount(u,[(a,1),(b,1)],""),(50000,c))
        self.assertEqual(best_discount(u,[(a,1)],"")[0],5000)
