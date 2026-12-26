from django.core.management.base import BaseCommand
from commerce.notices import scan_watches
from commerce.retention import scan_carts
class Command(BaseCommand):
    help="Scan opted-in product watches; internal notifications only"
    def handle(self,*args,**options):
        self.stdout.write(str(scan_watches()+scan_carts()))
