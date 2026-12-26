import json
from django.test import TestCase
from django.contrib.auth import get_user_model
from .models import Product,Variant
class ImportTests(TestCase):
    def setUp(self):
        self.u=get_user_model().objects.create_superuser(username="editor",password="test-password")
        self.client.force_login(self.u)
        self.data={"name":"Leg","slug":"leg","category":"leg","variants":[{"sku":"A","color":"plum","size":"M","price":100000,"cost":50000,"stock":2}]}
    def test_preview(self):
        self.client.post("/office/import/",{"payload":json.dumps(self.data),"action":"preview"})
        self.assertEqual(Product.objects.count(),0)
    def test_draft(self):
        self.client.post("/office/import/",{"payload":json.dumps(self.data),"action":"save"})
        self.assertFalse(Product.objects.get().active)
        self.assertEqual(Variant.objects.get().stock,2)
    def test_invalid_rolls_back(self):
        self.data["variants"].append(dict(self.data["variants"][0]))
        self.client.post("/office/import/",{"payload":json.dumps(self.data),"action":"save"})
        self.assertEqual(Product.objects.count(),0)
