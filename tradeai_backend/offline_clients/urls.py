from django.urls import path

from .views import *

urlpatterns = [
    path('client-upload/', clientsUploade.as_view(), name='client_upload'),
    path('single-client-create/', singleClientsUploade.as_view(), name='single_client_create'),
    path('all-clients/<str:user_id>/', getAlltheClientsForUser.as_view(), name="all_clients"),
    path('all-clients-extra/<str:user_id>/', getAllClientsExtraForUser.as_view(), name="all_clients_extra"),
    path('all-client-view/<str:user_id>/', singleClientsDetailsApi.as_view(), name="all_clients"),
    path('single-client/<int:id>/', singleClientsDetailsApi.as_view(), name="single_clients_view"),

    path('single-holdings-create/', SingleHoldingCreate.as_view(), name="single_holding_create"),
    path('single-holdings/<int:id>/', SingleHoldingDetailsApi.as_view(), name="single_holding_view"),

    path('holdings-upload/', holdingssUploade.as_view(), name="holding_upload"),

    path('health/<str:user_id>/', OfflineBrokersHealthView.as_view(), name="offline_brokers_health"),
    #email API
    path('send-mail/', SendMail.as_view(), name="send_email"),

    path('smtp-credentials/', SMTPCredentialsView.as_view(), name='smtp_credentials'),
    path('email-template/', EmailTemplateView.as_view(), name='email_template'),
]