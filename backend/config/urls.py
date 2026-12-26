from django.contrib import admin
from django.urls import path
from commerce.views import catalog, checkout
urlpatterns=[path("admin/",admin.site.urls),path("api/catalog/",catalog),path("api/checkout/",checkout)]
