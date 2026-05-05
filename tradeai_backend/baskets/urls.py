from django.urls import path

# from django.views.decorators.csrf import ensure_csrf_cookie  # Add this import
from .views import  *
from .views import BasketMasterApi,BasketSpreadLimitOrderAPI
urlpatterns = [
    path('order/', Basket.as_view(), name="Basket_Order"),
    path('data/', BasketMasterApi.as_view(), name="BasketMaster"),
    path('data/<int:pk>/', BasketMasterDetailView.as_view(), name="BasketDetail"),
    #f&o
    path('basket-item-detail/', BasketStockDetailAPIViews.as_view(), name="basket-item-detail"),
    path('basket-item-detail/<int:pk>/', BasketStockDetailViews.as_view(), name="basket-item-detail-views"),

    path('basket-instance/', BasketInstanceAPIViews.as_view(), name="basket-instance"),
    path('basket-instance/<int:pk>/', BasketInstanceViews.as_view(), name="basket-instance-views"),

    path('basket-instance-details/', BasketInstanceDetailsAPIViews.as_view(), name="basket-instance-details"),
    # path('basket-instance-details/<int:pk>/', BasketInstanceDetailsViews.as_view(), name="basket-instance-details-views"),


    path('basket-instance-squareof/<int:pk>/', BasketInstanceSquareofAPI.as_view(), name="basket-instance-squareof"),
    path('basket-instance-squareof/', BasketAllInstanceSquareofAPI.as_view(), name="basket-all-instance-squareof"),
    # Corrected URL for fetching future and options baskets
    # Path('basket/future-and-options/', BasketMasterApi.as_view(), name="fetch_future_and_options"),
    path('spread-limit-order/', BasketSpreadLimitOrderAPI.as_view(), name='spread_limit_order'),  # New URL pattern


]
