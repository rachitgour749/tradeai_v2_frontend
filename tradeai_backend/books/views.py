from django.utils.decorators import method_decorator
from django.views.decorators.csrf import csrf_exempt
# from rest_framework.response import JsonResponse
from rest_framework.views import APIView
from django.http import JsonResponse

from DillSerializer import CustomCache
from TTTFEPS.settings import ttuser_session_key

from offline_clients.models import OfflineHolding
from Brokers.Handler import MultiBrokerHandler
import datetime


class OrderBook(APIView):
    @method_decorator(csrf_exempt)
    def dispatch(self, *args, **kwargs):
        return super().dispatch(*args, **kwargs)

    def post(self, request, *args, **kwargs):
        try:
            client_ids = request.data.get('client_ids', [])
            obj = CustomCache.get(ttuser_session_key)
            if obj is None:
                return JsonResponse({'message': 'Session Expired (No session object)', 'data': None})
            
            obj_data_resp = obj.orderbook(client_ids)
            return JsonResponse({'message': 'OrderBook received', 'data': obj_data_resp})

        except Exception as e:
            return JsonResponse({'status': False, 'message': f'Session Expired (Error: {e})', 'error': f'{e}' })


class TradeBook(APIView):
    @method_decorator(csrf_exempt)
    def dispatch(self, *args, **kwargs):
        return super().dispatch(*args, **kwargs)

    def post(self, request, *args, **kwargs):
        try:
            client_ids = request.data.get('client_ids', [])
            obj = CustomCache.get(ttuser_session_key)
            if obj is None:
                return JsonResponse({'message': 'Session Expired', 'data': None})
            obj_data_resp = obj.tradebook(client_ids)
            return JsonResponse({'message': 'TradeBook received', 'data': obj_data_resp})
        except Exception as e:
            return JsonResponse({'status': False, 'message': 'Session Expired', 'error': f'{e}'})


class Holdings(APIView):
    @method_decorator(csrf_exempt)
    def dispatch(self, *args, **kwargs):
        return super().dispatch(*args, **kwargs)
    
    @staticmethod
    def oflineHoldings(offline_clients:list[str]):
        offline_holdings = OfflineHolding.objects.filter(client_id__in=offline_clients)
        transformed_holdings = []
        for holding in offline_holdings:
            transformed_holdings.append({
                "ISIN": str(holding.id),
                "RMSHoldingId": holding.id,
                "ClientId": holding.client_id,
                "ExchangeNSEInstrumentId": 0,
                "ExchangeBSEInstrumentId": holding.scripcode,
                "ExchangeMSEInstrumentId": 0,
                "HoldingType": 0,
                "HoldingQuantity": holding.quantity,
                "CollateralValuationType": 0,
                "Haircut": 0,
                "CollateralQuantity": holding.quantity,
                "CreatedBy": holding.client_name,
                "LastUpdatedBy": holding.client_name,
                "CreatedOn": datetime.datetime.now().isoformat(),
                "LastUpdatedOn": datetime.datetime.now().isoformat(),
                "UsedQuantity": 0,
                "IsCollateralHolding": True,
                "BuyAvgPrice": holding.buy_price,
                "IsBuyAvgPriceProvided": False,
                "AuthorizeQuantity": 0,
                "IsNeedToDelete": False,
                "PledgeQuantity": 0,
                "IsPledgeHolding": False,
                "Broker": holding.broker_name,
                "ClientName": holding.client_name,
                "ScripName": holding.symbol,
                "is_online": False
            })
        return transformed_holdings
    def post(self, request, *args, **kwargs):
        try:
            client_ids = request.data.get('client_ids', [])
            offline_clients = request.data.get('offline_client_ids', [])
            obj = CustomCache.get(ttuser_session_key)
            # if obj is None:
            #     return JsonResponse({'message': 'Session Expired', 'data': None})
            obj_data_resp = obj.holdings(client_ids)
            offline_holdings = self.oflineHoldings(offline_clients)
            data_resp = obj_data_resp + offline_holdings
            return JsonResponse({'message': 'Holdings received', 'data': data_resp})
        except Exception as e:
            return JsonResponse({'status': False, 'message': 'Session Expired', 'error': f'{e}'})



class DayPositions(APIView):
    @method_decorator(csrf_exempt)
    def dispatch(self, *args, **kwargs):
        return super().dispatch(*args, **kwargs)

    def post(self, request, *args, **kwargs):
        try:
            client_ids = request.data.get('client_ids', [])
            obj = CustomCache.get(ttuser_session_key)
            print(obj.all_accounts)
            if obj is None:
                return JsonResponse({'message': 'Session Expired', 'data': None})
            obj_data_resp = obj.positions_day(client_ids)
            return JsonResponse({'message': 'Day positions received', 'data': obj_data_resp})
        except Exception as e:
            return JsonResponse({'status': False, 'message': 'Session Expired', 'error': f'{e}'})


class NetPositions(APIView):
    @method_decorator(csrf_exempt)
    def dispatch(self, *args, **kwargs):
        return super().dispatch(*args, **kwargs)

    def post(self, request, *args, **kwargs):
        client_ids = request.data.get('client_ids', [])
        obj = CustomCache.get(ttuser_session_key)
        if obj is None:
            return JsonResponse({'message': 'Session Expired', 'data': None})
        obj_data_resp = obj.positions_net(client_ids)
        return JsonResponse({'message': 'Netpositions received', 'data': obj_data_resp})


class orderIdDetails(APIView):
    @method_decorator(csrf_exempt)
    def dispatch(self, *args, **kwargs):
        return super().dispatch(*args, **kwargs)
        
    def post(self, request):
        client_id = 'A54959749' #only for test
        AppOrderID = 'c7b9e1ef-bad4-4ee4-9700-127cf3a2b928' #only for test
        obj = CustomCache.get(ttuser_session_key)
        if obj is None:
            return JsonResponse({'message': 'Session Expired', 'data': None})
        obj_data_resp = obj.order_history(client_id, AppOrderID)
        return JsonResponse({'message': 'Order Details', 'data': obj_data_resp})
