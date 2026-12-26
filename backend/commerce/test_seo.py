from django.test import TestCase,override_settings
from .models import Product
class SEOTests(TestCase):
    def setUp(self):
        self.p=Product.objects.create(name="Leg",slug="leg",category="leg")
        Product.objects.create(name="Draft",slug="draft",category="leg",active=False)
    @override_settings(PUBLIC_INDEXING=False)
    def test_demo(self):
        self.assertContains(self.client.get("/robots.txt"),"Disallow: /")
        self.assertContains(self.client.get("/p/leg/"),"noindex,nofollow")
    @override_settings(PUBLIC_INDEXING=True,PUBLIC_ORIGIN="https://example.com")
    def test_sitemap(self):
        r=self.client.get("/sitemap.xml")
        self.assertContains(r,"https://example.com/p/leg/")
        self.assertNotContains(r,"/p/draft/")
    def test_redirect(self):
        self.assertRedirects(self.client.get(f"/product/{self.p.pk}/"),"/p/leg/",status_code=301)
    def test_draft_hidden(self):
        self.assertEqual(self.client.get("/p/draft/").status_code,404)
