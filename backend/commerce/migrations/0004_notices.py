from django.db import migrations,models
import django.db.models.deletion
from django.conf import settings
class Migration(migrations.Migration):
    dependencies=[("commerce","0003_club"),migrations.swappable_dependency(settings.AUTH_USER_MODEL)]
    operations=[
        migrations.CreateModel(name="Notice",fields=[("id",models.BigAutoField(auto_created=True,primary_key=True,serialize=False,verbose_name="ID")),("key",models.CharField(max_length=180,unique=True)),("title",models.CharField(max_length=180)),("body",models.TextField()),("created",models.DateTimeField(auto_now_add=True)),("read",models.BooleanField(default=False)),("user",models.ForeignKey(on_delete=django.db.models.deletion.CASCADE,to=settings.AUTH_USER_MODEL))]),
        migrations.CreateModel(name="ProductWatch",fields=[("id",models.BigAutoField(auto_created=True,primary_key=True,serialize=False,verbose_name="ID")),("last_price",models.PositiveBigIntegerField()),("last_stock",models.PositiveIntegerField()),("user",models.ForeignKey(on_delete=django.db.models.deletion.CASCADE,to=settings.AUTH_USER_MODEL)),("variant",models.ForeignKey(on_delete=django.db.models.deletion.CASCADE,to="commerce.variant"))],options={"constraints":[models.UniqueConstraint(fields=("user","variant"),name="unique_product_watch")]}),
    ]
