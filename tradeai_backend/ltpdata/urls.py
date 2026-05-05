from django.urls import path

from .views import LTPView, connect_xts_view

urlpatterns = [
    path('', LTPView.as_view(), name="ltp_views"),
    path('xts-ltp', connect_xts_view, name="xts-ltp"),
]
