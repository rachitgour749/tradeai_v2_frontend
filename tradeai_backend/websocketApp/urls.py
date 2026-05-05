from django.urls import path

from .views import websocketSubscribe, WebhookDetailsView, WebhookDetailView, ClientDetailView

urlpatterns = [
    path('subscribe/<str:wsBaseURL>/<str:user_id>/', websocketSubscribe, name="websocket_subscribe"),
    path('webhook_detail/', WebhookDetailsView.as_view(), name='webhook-details'),

    path('webhook_detail/<int:pk>/', WebhookDetailView.as_view(), name='webhook-details'),
    path('client_detail/<int:pk>/', ClientDetailView.as_view(), name='client-details'),
]
