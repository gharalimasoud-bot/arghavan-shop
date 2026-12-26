from django.core.management.base import BaseCommand,CommandError
from django.conf import settings
from django.db import transaction
from commerce.models import Product,Variant
class Command(BaseCommand):
    help="Seed fictional catalog only in a DEBUG demo environment"
    def handle(self,*args,**options):
        if not settings.DEBUG or settings.PUBLIC_INDEXING: raise CommandError("Isolated demo only")
        rows=[("sculpt","لگ Sculpt","لگ",690000),("flow","نیم‌تنه Flow","نیم‌تنه",490000),("essential","ست Essential","ست",1190000),("motion","تاپ Motion","تاپ",390000),("studio","ست Studio","ست",990000),("balance","ست Balance","ست",1090000)]
        with transaction.atomic():
            for slug,name,category,price in rows:
                p,created=Product.objects.get_or_create(slug="demo-"+slug,defaults={"name":name,"category":category,"description":"محصول نمونه؛ اطلاعات و قیمت واقعی نیست."})
                if not created: continue
                for size in ("S","M","L"):
                    Variant.objects.create(product=p,sku=f"DEMO-{slug}-{size}",color="نمونه",size=size,price=price,cost=price*60//100,stock=5)
        self.stdout.write("Fictional demo catalog ready")
