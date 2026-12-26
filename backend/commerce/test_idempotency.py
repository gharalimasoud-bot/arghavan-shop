import json
from uuid import uuid4
from django.test import TestCase
from django.contrib.auth import get_user_model
from .models import Product,Variant,Order,Notice,DemoCredit
class IdempotencyTests(TestCase):
    def test_replay(self):
        u=get_user_model().objects.create_user(username="buyer")
        self.client.force_login(u)
        p=Product.objects.create(name="Leg",slug="leg",category="leg")
        v=Variant.objects.create(product=p,sku="A",color="plum",size="M",price=100000,cost=50000,stock=5)
        key=str(uuid4())
        def buy(q):
            return self.client.post("/api/checkout/",json.dumps({"items":[{"variant":v.pk,"quantity":q}]}),content_type="application/json",HTTP_IDEMPOTENCY_KEY=key)
        a,b=buy(1),buy(1)
        self.assertEqual((a.status_code,b.status_code),(201,200))
        self.assertEqual(a.json()["id"],b.json()["id"])
        self.assertEqual(buy(2).status_code,409)
        v.refresh_from_db()
        self.assertEqual(v.stock,4)
        self.assertEqual(Order.objects.count(),1)
        self.assertEqual(Notice.objects.count(),1)
        self.assertEqual(DemoCredit.objects.count(),1)
