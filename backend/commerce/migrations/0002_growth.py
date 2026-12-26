from django.db import migrations,models
import django.db.models.deletion
class Migration(migrations.Migration):
    dependencies=[("commerce","0001_initial")]
    operations=[
        migrations.AddField(model_name="campaign",name="fixed",field=models.PositiveBigIntegerField(default=0)),
        migrations.AddField(model_name="campaign",name="category",field=models.CharField(max_length=100,blank=True)),
        migrations.AddField(model_name="campaign",name="product",field=models.ForeignKey(null=True,blank=True,on_delete=django.db.models.deletion.PROTECT,to="commerce.product")),
        migrations.AddField(model_name="campaign",name="minimum",field=models.PositiveBigIntegerField(default=0)),
        migrations.AddField(model_name="campaign",name="usage_limit",field=models.PositiveIntegerField(default=0)),
        migrations.AddField(model_name="campaign",name="once_per_customer",field=models.BooleanField(default=False)),
        migrations.AddField(model_name="campaign",name="first_order",field=models.BooleanField(default=False)),
        migrations.AddField(model_name="order",name="campaign",field=models.ForeignKey(null=True,blank=True,on_delete=django.db.models.deletion.PROTECT,to="commerce.campaign")),
    ]
