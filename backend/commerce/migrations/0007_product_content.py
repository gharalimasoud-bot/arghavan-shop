from django.db import migrations,models
import django.db.models.deletion
class Migration(migrations.Migration):
    dependencies=[("commerce","0006_checkout_request")]
    operations=[
        migrations.AddField(model_name="product",name="seo_title",field=models.CharField(max_length=180,blank=True,default="")),
        migrations.AddField(model_name="product",name="seo_description",field=models.CharField(max_length=320,blank=True,default="")),
        migrations.AddField(model_name="product",name="size_guide",field=models.CharField(max_length=4000,blank=True,default="")),
        migrations.AddField(model_name="product",name="material",field=models.CharField(max_length=1000,blank=True,default="")),
        migrations.AddField(model_name="product",name="care",field=models.CharField(max_length=1000,blank=True,default="")),
        migrations.AddField(model_name="product",name="instagram_caption",field=models.CharField(max_length=4000,blank=True,default="")),
        migrations.CreateModel(name="ProductPhoto",fields=[("id",models.BigAutoField(auto_created=True,primary_key=True,serialize=False,verbose_name="ID")),("image",models.CharField(max_length=500)),("position",models.PositiveSmallIntegerField(default=0)),("product",models.ForeignKey(on_delete=django.db.models.deletion.CASCADE,related_name="photos",to="commerce.product"))],options={"ordering":["position","pk"]}),
    ]
