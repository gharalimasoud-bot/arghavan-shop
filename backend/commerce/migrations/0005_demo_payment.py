from django.db import migrations,models
import django.db.models.deletion
class Migration(migrations.Migration):
    dependencies=[("commerce","0004_notices")]
    operations=[
        migrations.CreateModel(name="DemoShipment",fields=[("id",models.BigAutoField(auto_created=True,primary_key=True,serialize=False,verbose_name="ID")),("recipient",models.CharField(max_length=120)),("phone",models.CharField(max_length=20)),("province",models.CharField(max_length=80)),("city",models.CharField(max_length=80)),("address",models.TextField(max_length=500)),("postal_code",models.CharField(max_length=10)),("fee",models.PositiveBigIntegerField(default=0)),("tracking",models.CharField(blank=True,max_length=100)),("order",models.OneToOneField(on_delete=django.db.models.deletion.PROTECT,related_name="shipment",to="commerce.order"))]),
        migrations.CreateModel(name="DemoPayment",fields=[("id",models.BigAutoField(auto_created=True,primary_key=True,serialize=False,verbose_name="ID")),("reference",models.UUIDField(editable=False,unique=True)),("amount",models.PositiveBigIntegerField()),("created",models.DateTimeField(auto_now_add=True)),("order",models.OneToOneField(on_delete=django.db.models.deletion.PROTECT,related_name="payment",to="commerce.order"))]),
    ]
