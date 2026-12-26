import json
from concurrent.futures import ThreadPoolExecutor
from threading import Barrier
from django.db import connection,close_old_connections
from django.test import TransactionTestCase,Client
from django.contrib.auth import get_user_model
from .models import Product,Variant,Order
class ConcurrentCheckoutTests(TransactionTestCase):
    def test_last_item(self):
        if connection.vendor!="postgresql":
            self.skipTest("Requires PostgreSQL row locking")
        U=get_user_model()
        users=[U.objects.create_user(username="buyer"+str(i)) for i in range(2)]
        p=Product.objects.create(name="Leg",slug="leg",category="leg")
        v=Variant.objects.create(product=p,sku="LAST",color="plum",size="M",price=100000,cost=50000,stock=1)
        barrier=Barrier(2)
        def buy(uid):
            close_old_connections()
            try:
                c=Client()
                c.force_login(U.objects.get(pk=uid))
                barrier.wait(timeout=15)
                return c.post("/api/checkout/",json.dumps({"items":[{"variant":v.pk,"quantity":1}]}),content_type="application/json").status_code
            finally:
                close_old_connections()
        with ThreadPoolExecutor(max_workers=2) as pool:
            results=list(pool.map(buy,[u.pk for u in users]))
        self.assertEqual(sorted(results),[201,409])
        v.refresh_from_db()
        self.assertEqual(v.stock,0)
        self.assertEqual(Order.objects.count(),1)
