from django.contrib import admin
from django.urls import path
from django.contrib.auth import views as auth_views
from commerce.views import catalog, checkout
from commerce.web import storefront, product, product_slug, basket, add, remove, submit
from commerce.office import dashboard, ai_import
from commerce.club import account, referral, crm
from commerce.seo import robots,sitemap
from commerce.notices import inbox,mark_read,watch
from commerce.payments import payment
from commerce.operations import operations,edit
from commerce.campaign_report import report as campaign_report
from commerce.retention import preference
from commerce.lifecycle import manage_order,invoice
from commerce.finance import finance
from commerce.audit import audit,health
urlpatterns=[path('office/audit/',audit),path('healthz/',health),path('office/finance/',finance),path('office/order/<int:pk>/',manage_order,name='office-order'),path('invoice/<int:pk>/',invoice,name='invoice'),path('club/reminders/',preference),path('office/campaign-report/',campaign_report),path('office/manage/<str:section>/',operations,name='office-operations'),path('office/manage/<str:section>/add/',edit,name='office-add'),path('office/manage/<str:section>/<int:pk>/',edit,name='office-edit'),path('payment/demo/<int:pk>/',payment,name='demo-payment'),path('notices/',inbox),path('notices/read/',mark_read),path('notices/watch/',watch),path('robots.txt',robots),path('sitemap.xml',sitemap),path('p/<str:slug>/',product_slug,name='product-slug'),path('club/',account),path('club/referral/',referral),path('office/crm/',crm),path('office/',dashboard),path('office/import/',ai_import),path("admin/",admin.site.urls),path("api/catalog/",catalog),path("api/checkout/",checkout),path("",storefront),path("product/<int:pk>/",product),path("cart/",basket),path("cart/add/",add),path("cart/remove/",remove),path("cart/submit/",submit),path("login/",auth_views.LoginView.as_view(template_name="commerce/login.html"),name="login")]

from django.conf import settings
from django.conf.urls.static import static
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL,document_root=settings.MEDIA_ROOT)
