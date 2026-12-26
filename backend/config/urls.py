from django.contrib import admin
from django.urls import path
from django.contrib.auth import views as auth_views
from commerce.views import catalog, checkout
from commerce.web import storefront, product, basket, add, remove, submit
urlpatterns=[path("admin/",admin.site.urls),path("api/catalog/",catalog),path("api/checkout/",checkout),path("",storefront),path("product/<int:pk>/",product),path("cart/",basket),path("cart/add/",add),path("cart/remove/",remove),path("cart/submit/",submit),path("login/",auth_views.LoginView.as_view(template_name="commerce/login.html"),name="login")]
