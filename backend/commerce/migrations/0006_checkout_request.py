from django.db import migrations,models
import django.db.models.deletion
from django.conf import settings
class Migration(migrations.Migration):
    dependencies=[("commerce","0005_demo_payment"),migrations.swappable_dependency(settings.AUTH_USER_MODEL)]
    operations=[migrations.CreateModel(name="CheckoutRequest",fields=[("id",models.BigAutoField(auto_created=True,primary_key=True,serialize=False,verbose_name="ID")),("key",models.UUIDField()),("fingerprint",models.CharField(max_length=64)),("customer",models.ForeignKey(on_delete=django.db.models.deletion.PROTECT,to=settings.AUTH_USER_MODEL)),("order",models.OneToOneField(null=True,on_delete=django.db.models.deletion.PROTECT,to="commerce.order"))],options={"constraints":[models.UniqueConstraint(fields=("customer","key"),name="unique_checkout_request")]})]
