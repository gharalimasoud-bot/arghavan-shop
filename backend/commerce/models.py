from django.db import models
from django.conf import settings
from django.core.validators import MaxValueValidator, MinValueValidator
class Product(models.Model):
    name=models.CharField(max_length=180)
    slug=models.SlugField(unique=True,allow_unicode=True)
    category=models.CharField(max_length=100)
    description=models.TextField(blank=True)
    image=models.CharField(max_length=500,blank=True)
    seo_title=models.CharField(max_length=180,blank=True,default="")
    seo_description=models.CharField(max_length=320,blank=True,default="")
    size_guide=models.CharField(max_length=4000,blank=True,default="")
    material=models.CharField(max_length=1000,blank=True,default="")
    care=models.CharField(max_length=1000,blank=True,default="")
    instagram_caption=models.CharField(max_length=4000,blank=True,default="")
    active=models.BooleanField(default=True)
    def __str__(self): return self.name
class Variant(models.Model):
    product=models.ForeignKey(Product,on_delete=models.PROTECT,related_name="variants")
    sku=models.CharField(max_length=80,unique=True)
    color=models.CharField(max_length=60)
    size=models.CharField(max_length=30)
    price=models.PositiveBigIntegerField()
    cost=models.PositiveBigIntegerField()
    stock=models.PositiveIntegerField(default=0)
    class Meta:
        constraints=[models.UniqueConstraint(fields=["product","color","size"],name="unique_product_variant")]
    def __str__(self): return self.sku
class Campaign(models.Model):
    code=models.CharField(max_length=50,blank=True)
    percent=models.PositiveSmallIntegerField(validators=[MinValueValidator(1),MaxValueValidator(90)])
    label=models.CharField(max_length=120,blank=True,default="")
    owner=models.ForeignKey(settings.AUTH_USER_MODEL,null=True,blank=True,on_delete=models.PROTECT)
    minimum_units=models.PositiveIntegerField(default=1)
    second_item=models.BooleanField(default=False)
    starts=models.DateTimeField()
    ends=models.DateTimeField()
    active=models.BooleanField(default=True)
    fixed=models.PositiveBigIntegerField(default=0)
    category=models.CharField(max_length=100,blank=True)
    product=models.ForeignKey(Product,null=True,blank=True,on_delete=models.PROTECT)
    minimum=models.PositiveBigIntegerField(default=0)
    usage_limit=models.PositiveIntegerField(default=0)
    once_per_customer=models.BooleanField(default=False)
    first_order=models.BooleanField(default=False)
    class Meta:
        constraints=[models.UniqueConstraint(models.functions.Lower("code"),condition=~models.Q(code=""),name="unique_nonempty_campaign_code")]
class Order(models.Model):
    customer=models.ForeignKey(settings.AUTH_USER_MODEL,on_delete=models.PROTECT)
    created=models.DateTimeField(auto_now_add=True)
    status=models.CharField(max_length=20,default="demo")
    campaign=models.ForeignKey(Campaign,null=True,blank=True,on_delete=models.PROTECT)
    subtotal=models.PositiveBigIntegerField()
    discount=models.PositiveBigIntegerField()
    total=models.PositiveBigIntegerField()
class OrderLine(models.Model):
    order=models.ForeignKey(Order,on_delete=models.PROTECT,related_name="lines")
    variant=models.ForeignKey(Variant,on_delete=models.PROTECT)
    quantity=models.PositiveIntegerField()
    unit_price=models.PositiveBigIntegerField()
    unit_cost=models.PositiveBigIntegerField()
class Expense(models.Model):
    description=models.CharField(max_length=200)
    amount=models.PositiveBigIntegerField()
    created=models.DateTimeField(auto_now_add=True)

class ClubProfile(models.Model):
    user=models.OneToOneField(settings.AUTH_USER_MODEL,on_delete=models.PROTECT,related_name="club")
    referral_code=models.CharField(max_length=32,unique=True)
    referred_by=models.ForeignKey(settings.AUTH_USER_MODEL,null=True,blank=True,on_delete=models.PROTECT,related_name="club_referrals")
    created=models.DateTimeField(auto_now_add=True)
class DemoCredit(models.Model):
    user=models.ForeignKey(settings.AUTH_USER_MODEL,on_delete=models.PROTECT)
    amount=models.BigIntegerField()
    reason=models.CharField(max_length=200)
    order=models.OneToOneField(Order,null=True,blank=True,on_delete=models.PROTECT)
    created=models.DateTimeField(auto_now_add=True)

class Notice(models.Model):
    user=models.ForeignKey(settings.AUTH_USER_MODEL,on_delete=models.CASCADE)
    key=models.CharField(max_length=180,unique=True)
    title=models.CharField(max_length=180)
    body=models.TextField()
    created=models.DateTimeField(auto_now_add=True)
    read=models.BooleanField(default=False)
class ProductWatch(models.Model):
    user=models.ForeignKey(settings.AUTH_USER_MODEL,on_delete=models.CASCADE)
    variant=models.ForeignKey(Variant,on_delete=models.CASCADE)
    last_price=models.PositiveBigIntegerField()
    last_stock=models.PositiveIntegerField()
    class Meta:
        constraints=[models.UniqueConstraint(fields=["user","variant"],name="unique_product_watch")]

class DemoShipment(models.Model):
    order=models.OneToOneField(Order,on_delete=models.PROTECT,related_name="shipment")
    recipient=models.CharField(max_length=120)
    phone=models.CharField(max_length=20)
    province=models.CharField(max_length=80)
    city=models.CharField(max_length=80)
    address=models.TextField(max_length=500)
    postal_code=models.CharField(max_length=10)
    fee=models.PositiveBigIntegerField(default=0)
    tracking=models.CharField(max_length=100,blank=True)
class DemoPayment(models.Model):
    order=models.OneToOneField(Order,on_delete=models.PROTECT,related_name="payment")
    reference=models.UUIDField(unique=True,editable=False)
    amount=models.PositiveBigIntegerField()
    created=models.DateTimeField(auto_now_add=True)

class CheckoutRequest(models.Model):
    customer=models.ForeignKey(settings.AUTH_USER_MODEL,on_delete=models.PROTECT)
    key=models.UUIDField()
    fingerprint=models.CharField(max_length=64)
    order=models.OneToOneField(Order,null=True,on_delete=models.PROTECT)
    class Meta:
        constraints=[models.UniqueConstraint(fields=["customer","key"],name="unique_checkout_request")]

class ProductPhoto(models.Model):
    product=models.ForeignKey(Product,on_delete=models.CASCADE,related_name="photos")
    image=models.CharField(max_length=500)
    position=models.PositiveSmallIntegerField(default=0)
    class Meta:
        ordering=["position","pk"]

class CartReminder(models.Model):
    user=models.OneToOneField(settings.AUTH_USER_MODEL,on_delete=models.CASCADE)
    key=models.UUIDField()
    updated=models.DateTimeField(auto_now=True)
    pending=models.BooleanField(default=True)
    enabled=models.BooleanField(default=False)
