from django.urls import path
from django.views.decorators.csrf import ensure_csrf_cookie  # Add this import
from .views import OrderBook, TradeBook, Holdings, DayPositions, NetPositions, orderIdDetails

urlpatterns = [
    path('orderbook/', ensure_csrf_cookie(OrderBook.as_view()), name='orderbook'),  # Use ensure_csrf_cookie
    path('tradebook/', ensure_csrf_cookie(TradeBook.as_view()), name='tradebook'),  # Use ensure_csrf_cookie
    path('holdings/', ensure_csrf_cookie(Holdings.as_view()), name='holdings'),  # Use ensure_csrf_cookie
    path('positions/net/', ensure_csrf_cookie(NetPositions.as_view()), name='netpos'),  # Use ensure_csrf_cookie
    path('positions/day/', ensure_csrf_cookie(DayPositions.as_view()), name='daypos'),  # Use ensure_csrf_cookie
    path('orderIdDetails/', ensure_csrf_cookie(orderIdDetails.as_view()), name='orderIdDetails'),  # Use ensure_csrf_cookie

]
