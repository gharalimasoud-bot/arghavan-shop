from django.db import migrations,models
from django.conf import settings
import django.db.models.deletion
class Migration(migrations.Migration):
    dependencies=[("commerce","0008_campaign_options"),migrations.swappable_dependency(settings.AUTH_USER_MODEL)]
    operations=[migrations.CreateModel(name="CartReminder",fields=[("id",models.BigAutoField(auto_created=True,primary_key=True,serialize=False,verbose_name="ID")),("key",models.UUIDField()),("updated",models.DateTimeField(auto_now=True)),("pending",models.BooleanField(default=True)),("enabled",models.BooleanField(default=False)),("user",models.OneToOneField(on_delete=django.db.models.deletion.CASCADE,to=settings.AUTH_USER_MODEL))])]
