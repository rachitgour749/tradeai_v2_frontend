from django.urls import path

# from django.views.decorators.csrf import ensure_csrf_cookie  # Add this import
from .views import OrderView, OrderViewDetails, OrderSquareOffView, ConvertPosition, UploadOrderFileView, PlaceOrdersFromFileView

urlpatterns = [
    path('', OrderView.as_view(), name='order'),
    path('square-off/', OrderSquareOffView.as_view(), name='square_off'),
    path('details/', OrderViewDetails.as_view(), name='order-details'),
    path('convert-position/', ConvertPosition.as_view(), name='convert-position'),
    path('upload-orders/', UploadOrderFileView.as_view(), name='upload-orders'),
    path('place-orders-from-file/', PlaceOrdersFromFileView.as_view(), name='place-orders-from-file'),
]
