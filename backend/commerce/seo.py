from django.conf import settings
from django.http import HttpResponse
from django.urls import reverse
from django.utils.xmlutils import SimplerXMLGenerator
from io import StringIO
from .models import Product
def canonical(request,path):
    return settings.PUBLIC_ORIGIN.rstrip("/")+path if settings.PUBLIC_ORIGIN else request.build_absolute_uri(path)
def robots(request):
    if not settings.PUBLIC_INDEXING:
        return HttpResponse("User-agent: *\nDisallow: /\n",content_type="text/plain")
    return HttpResponse("User-agent: *\nDisallow: /admin/\nDisallow: /office/\nDisallow: /cart/\nDisallow: /club/\nDisallow: /api/\nDisallow: /login/\nSitemap: "+canonical(request,"/sitemap.xml")+"\n",content_type="text/plain")
def sitemap(request):
    out=StringIO()
    xml=SimplerXMLGenerator(out,"utf-8")
    xml.startDocument()
    xml.startElement("urlset",{"xmlns":"http://www.sitemaps.org/schemas/sitemap/0.9"})
    if settings.PUBLIC_INDEXING:
        paths=["/"]+[reverse("product-slug",kwargs={"slug":p.slug}) for p in Product.objects.filter(active=True).only("slug")]
        for path in paths:
            xml.startElement("url",{})
            xml.addQuickElement("loc",canonical(request,path))
            xml.endElement("url")
    xml.endElement("urlset")
    xml.endDocument()
    return HttpResponse(out.getvalue(),content_type="application/xml")
def seo_context(request):
    return {"public_indexing":settings.PUBLIC_INDEXING}
