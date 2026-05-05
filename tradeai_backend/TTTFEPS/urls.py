from django.contrib import admin
from django.urls import path, include

from baskets.views import BasketMasterApi

from .settings import mode

from drf_yasg import openapi
from drf_yasg.views import get_schema_view
from rest_framework import permissions

schema_view = get_schema_view(
    openapi.Info(
        title="Trade Ai 1 API",
        default_version='v1',
        description="Trade Ai 1 API",
        terms_of_service="https://www.google.com/policies/terms/",
        contact=openapi.Contact(email="contact@tradeai1.local"),
        license=openapi.License(name="BSD License"),
    ),
    public=True,
    permission_classes=(permissions.AllowAny,),
)

urlpatterns = [
    path('', include('client.urls')),
    path('swagger/', schema_view.with_ui('swagger', cache_timeout=0), name='schema-swagger-ui'),
    path('redoc/', schema_view.with_ui('redoc', cache_timeout=0), name='schema-redoc'),
    path(f'{mode}/admin/', admin.site.urls),
    path(f'{mode}/client/', include('client.urls')),
    path(f'{mode}/transactions/', include('books.urls')),
    path(f'{mode}/order/', include('orders.urls')),
    path(f'{mode}/basket/', include('baskets.urls')),
    # path(f'{mode}/websocket/', include('websockets.urls')),
    path(f'{mode}/ltp/', include('ltpdata.urls')),
    path(f'{mode}/websocket/', include('websocketApp.urls')),
    path(f'{mode}/offline/', include('offline_clients.urls')),
    # path(f'{mode}/future-and-options/', include('baskets.urls')),
    # New URL for fetching future and options baskets
    # path(f'{mode}/future-and-options/', BasketMasterApi.as_view(), name='fetch_future_and_options'),
]





# Swagger init

"""

from rest_framework import permissions
from drf_yasg.views import get_schema_view
from drf_yasg import openapi


schema_view = get_schema_view(
    openapi.Info(
        title="TradeTezz API (in-house)",
        default_version='v2.Stable',
        description="TradeTezz's Backend",
        terms_of_service="NA/Private",
        contact=openapi.Contact(email="chetant@wealthwisers.in"),
        license=openapi.License(name="Copyright Wealthwisers Technologies"),
    ),
    public=True,
    permission_classes=[permissions.AllowAny, ],
)

urlpatterns = [
    path(f'{mode}/oai<format>/', schema_view.without_ui(cache_timeout=0), name='schema-json'),
    path(f'{mode}/oai/', schema_view.with_ui('swagger', cache_timeout=0), name='schema-swagger-ui'),
    path(f'{mode}/docs/', schema_view.with_ui('redoc', cache_timeout=0), name='schema-redoc'),



"""