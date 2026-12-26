from django.db import migrations,models
from django.conf import settings
import django.db.models.deletion
import django.db.models.functions
class Migration(migrations.Migration):
    dependencies=[("commerce","0007_product_content"),migrations.swappable_dependency(settings.AUTH_USER_MODEL)]
    operations=[
        migrations.AlterField(model_name="campaign",name="code",field=models.CharField(blank=True,max_length=50)),
        migrations.AddField(model_name="campaign",name="label",field=models.CharField(blank=True,default="",max_length=120)),
        migrations.AddField(model_name="campaign",name="owner",field=models.ForeignKey(blank=True,null=True,on_delete=django.db.models.deletion.PROTECT,to=settings.AUTH_USER_MODEL)),
        migrations.AddField(model_name="campaign",name="minimum_units",field=models.PositiveIntegerField(default=1)),
        migrations.AddField(model_name="campaign",name="second_item",field=models.BooleanField(default=False)),
        migrations.AddConstraint(model_name="campaign",constraint=models.UniqueConstraint(django.db.models.functions.Lower("code"),condition=~models.Q(code=""),name="unique_nonempty_campaign_code")),
    ]
