from django.db import migrations,models
import django.db.models.deletion
from django.conf import settings
class Migration(migrations.Migration):
    dependencies=[("commerce","0002_growth"),migrations.swappable_dependency(settings.AUTH_USER_MODEL)]
    operations=[
        migrations.CreateModel(name="ClubProfile",fields=[("id",models.BigAutoField(auto_created=True,primary_key=True,serialize=False,verbose_name="ID")),("referral_code",models.CharField(max_length=32,unique=True)),("created",models.DateTimeField(auto_now_add=True)),("user",models.OneToOneField(on_delete=django.db.models.deletion.PROTECT,related_name="club",to=settings.AUTH_USER_MODEL)),("referred_by",models.ForeignKey(null=True,blank=True,on_delete=django.db.models.deletion.PROTECT,related_name="club_referrals",to=settings.AUTH_USER_MODEL))]),
        migrations.CreateModel(name="DemoCredit",fields=[("id",models.BigAutoField(auto_created=True,primary_key=True,serialize=False,verbose_name="ID")),("amount",models.BigIntegerField()),("reason",models.CharField(max_length=200)),("created",models.DateTimeField(auto_now_add=True)),("user",models.ForeignKey(on_delete=django.db.models.deletion.PROTECT,to=settings.AUTH_USER_MODEL)),("order",models.OneToOneField(null=True,blank=True,on_delete=django.db.models.deletion.PROTECT,to="commerce.order"))]),
    ]
