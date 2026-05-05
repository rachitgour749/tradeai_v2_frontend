from django.urls import path

from .views import *

urlpatterns = [
    path('api/prod/client/upload/login/', ClientLoginView.as_view(), name='client-login'),
    path('api/prod/client/single-client-login/', SingleClientLoginView.as_view(), name='single-client-login'), # for single cilent add

    path('api/prod/client/all/', GetAllClientsView.as_view(), name='client-all'),
    path('api/prod/client/reconnect/', ReconnectClientsView.as_view(), name='client-reconnect'),
    path('api/prod/client/delete/all/', DeleteClientView.as_view(), name='client-delete-all'),
    path('api/prod/client/delete/<str:client_id>/', DeleteClientView.as_view(), name='client-delete-by-id'),
    path('api/prod/client/update/<str:client_id>/', UpdateClientView.as_view(), name='client-update'),


    path("api/prod/client/toggle-proxy/", ToggleProxyMandatoryView.as_view(), name="toggle-proxy"),

    path('login/', LoginView.as_view(), name='login'),
    path('delete-single-client/<str:client_id>/', deleteSingleClient.as_view(), name='single_delete_client'),
    path('margin/', MarginView.as_view(), name='margin'),
    path('invested_margin/', investedMarginView.as_view(), name='margin'),
    path('health/', BrokerHealthStatus.as_view(), name='brokerhealth'),
    path('stop_service/', stop_service, name='stop_service'),
    path('totp/', TotpGenerate.as_view(), name='totp'),
    path('optxchain/', OptionChain.as_view(), name='optxchain'),
    path('opt-chain/scripBook/', optChainScripBook.as_view(), name='scripBook'),
    path('opt-chain/scripCode/', optChainScripCode.as_view(), name='scripCode'),
    path('fno-expiry-list/', futureExpiryList.as_view(), name='future_expiry_list'),
    path('option-expiry-list/', optionExpiryList.as_view(), name='option_expiry_list'),
    path('opt-chain/data/', optChainData.as_view(), name='opt_chain_data'),
    path('opt-chain/full-data/', optChainFullData.as_view(), name='opt_chain_full_data'),
    path('opt-chain/full-data-new/', optChainFullDataNew.as_view(), name='opt_chain_full_data'),
    path('ltp_data/', LtpData.as_view(), name='ltpdata'),
    path('icici-otp/', OTP.as_view(), name='icici-otp'),
    path('accessToken/<str:client_id>/', GetAccessToken.as_view(), name='GetAccessToken'),
    path('get-current-futures-symbol/', getCurrentFuturesSymbol.as_view(), name='getCurrentFuturesSymbol'),
    path('get-login-users/', AllLoginUsers.as_view(), name='get_login_users'),
    path('get-IIFL-SMC-accounts/', getIIFLSMCAccount.as_view(), name='get_IIFL_SMC_accounts'),
    path('get-stock/', getStockCode.as_view(), name = 'get_stock-code'),
    path('get-stock-groupBy/', getStockCodeGroupByForD.as_view(), name = 'get_stock_group'),
    path('invested_stock_quantity/', investedQuantityForStock.as_view(), name='invested_quantity'),
    path('lotsize-of-stock/', lotsizeOfStock.as_view(), name='lotsize_of_stock'),
    path('clients-list/', getClientsList.as_view(), name="clients_list"),
    path('watchlist-master/', watchlist_master_list_create, name='watchlist-master-list-create'),
    path('watchlist-master/<int:pk>/', watchlist_master_detail, name='watchlist-master-detail'),
    path('watchlist-details/', watchlist_details_list_create, name='watchlist-details-list-create'),
    path('watchlist-details/<int:pk>/', watchlist_details_detail, name='watchlist-details-detail'),
    path('watchlist-details-by-watchlistId/<int:watchlist_id>/', watchlist_details_by_master, name='watchlist-details-by-master'),
    path('watchlist_by_user/<str:userId>/', get_watchlist_by_user, name='get_watchlist_by_user'),    
]
