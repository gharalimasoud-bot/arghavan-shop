import json,tempfile
from io import BytesIO
from PIL import Image
from django.test import TestCase,override_settings
from django.core.files.uploadedfile import SimpleUploadedFile
from django.contrib.auth import get_user_model
from .models import Product,ProductPhoto
class AIContentTests(TestCase):
    def test_gallery(self):
        self.client.force_login(get_user_model().objects.create_superuser(username="editor",password="test"))
        d={"name":"Leg","slug":"leg","category":"leg","seo_title":"Leg SEO","variants":[{"sku":"A","color":"plum","size":"M","price":100,"cost":50,"stock":1}]}
        buf=BytesIO()
        Image.new("RGB",(20,20)).save(buf,format="PNG")
        with tempfile.TemporaryDirectory() as root,override_settings(MEDIA_ROOT=root):
            images=[SimpleUploadedFile(str(i)+".png",buf.getvalue(),content_type="image/png") for i in range(2)]
            self.client.post("/office/import/",{"payload":json.dumps(d),"action":"save","image":images})
            self.assertEqual(Product.objects.get().seo_title,"Leg SEO")
            self.assertEqual(ProductPhoto.objects.count(),2)
