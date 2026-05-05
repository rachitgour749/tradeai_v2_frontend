from django.shortcuts import render
from django.http import JsonResponse
import websocket
import json
import threading
import logging
from django.shortcuts import get_object_or_404
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from .models import WebhookDetails, ClientDetails, WebhookOrderDetails
from .serializers import WebhookDetailsSerializer
from django.views.decorators.csrf import csrf_exempt
from .serializers import WebhookDetailsSerializer, ClientDetailsSerializer, WebhookOrderDetailsSerializer
from DillSerializer import CustomCache
from TTTFEPS.settings import ttuser_session_key
from sqlalchemy import create_engine, text
from TTTFEPS.settings import BASE_DIR
# Create your views here.

logger = logging.getLogger(__name__)

def on_message(ws, message):
    try:
        data = json.loads(message)
        inner_data = json.loads(data['message'])
        if inner_data:
            processOrder(inner_data)
    except json.JSONDecodeError:
        print("Received message (Non-JSON):", message)

def on_error(ws, error):
    print("Error:", error)

def on_close(ws, close_status_code, close_msg):
    print("Closed connection")

def on_open(ws):
    print("Connection opened")


def start_websocket(wsBaseURL, user_id):
    ws_url = f"ws://{wsBaseURL}/ws/socket-server/{user_id}/"  
    ws = websocket.WebSocketApp(ws_url,
                                on_message=on_message,
                                on_error=on_error,
                                on_close=on_close)
    ws.on_open = on_open
    ws.run_forever()


def websocketSubscribe(request,wsBaseURL, user_id):
    response_data = {'message': f'{user_id} websocket subscribe function called successfully'}
    
    websocket_thread = threading.Thread(target=start_websocket, args=(wsBaseURL,user_id))
    websocket_thread.start()
    
    return JsonResponse(response_data)


class WebhookDetailsView(APIView):
    def get(self, request):
            webhooks = WebhookDetails.objects.all()
            serializer = WebhookDetailsSerializer(webhooks, many=True)
            return Response(serializer.data)


    @csrf_exempt
    def post(self, request):
        webhook_data = request.data

        webhook_serializer = WebhookDetailsSerializer(data=webhook_data)
        if webhook_serializer.is_valid():
            webhook_instance = webhook_serializer.save()
        else:
            return Response(webhook_serializer.errors, status=status.HTTP_400_BAD_REQUEST)

        clients_data = webhook_data.get('clients', [])
        for client_data in clients_data:
            client_data['webhook_details'] = webhook_instance.id
            client_serializer = ClientDetailsSerializer(data=client_data)
            if client_serializer.is_valid():
                client_serializer.save()
            else:
                webhook_instance.delete()
                return Response(client_serializer.errors, status=status.HTTP_400_BAD_REQUEST)

        return Response({"message": "Webhook details and associated clients saved successfully."},
                        status=status.HTTP_201_CREATED)
    
class WebhookDetailView(APIView):
    def get(self, request, pk):
        single_webhook = get_object_or_404(WebhookDetails, id=pk)
        webhook_data = WebhookDetailsSerializer(single_webhook).data
        related_clients = ClientDetails.objects.filter(webhook_details=single_webhook)
        client_data = ClientDetailsSerializer(related_clients, many=True).data
        order_history = WebhookOrderDetails.objects.filter(webhook_details=single_webhook).order_by('-created_at')
        history_data = WebhookOrderDetailsSerializer(order_history, many=True).data
        webhook_data['history'] = history_data
        webhook_data['client_details'] = client_data
        return Response(webhook_data, status=status.HTTP_200_OK)
    

    @csrf_exempt
    def put(self, request, pk):
        try:
            single_webhook = WebhookDetails.objects.get(pk=pk)
        except WebhookDetails.DoesNotExist:
            return JsonResponse({"message": "Data Not Found"}, status=status.HTTP_404_NOT_FOUND)

        webhook_data = request.data
        webhook_serializer = WebhookDetailsSerializer(single_webhook, data=webhook_data)
        if webhook_serializer.is_valid():
            webhook_instance = webhook_serializer.save()
        else:
            return JsonResponse(webhook_serializer.errors, status=status.HTTP_400_BAD_REQUEST)

        clients_data = webhook_data.get('clients', [])
        for client_data in clients_data:
            client_id = client_data.get('client_id')
            quantity = client_data.get('quantity')

            existing_client = ClientDetails.objects.filter(webhook_details=single_webhook, client_id=client_id).first()
            if existing_client:
                existing_client.quantity = quantity
                existing_client.save()
            else:
                client_data['webhook_details'] = single_webhook.id
                client_serializer = ClientDetailsSerializer(data=client_data)
                if client_serializer.is_valid():
                    client_serializer.save()
                else:
                    return JsonResponse({"error": "Failed to create client"}, status=status.HTTP_400_BAD_REQUEST)

        return JsonResponse({"message": "Webhook and associated clients updated successfully"}, status=status.HTTP_200_OK)
    

    def delete(self, request, pk):
        try:
            single_webhook = WebhookDetails.objects.get(pk=pk)
        except WebhookDetails.DoesNotExist:
            return JsonResponse({"message": "Data Not Found"}, status=status.HTTP_404_NOT_FOUND)

        single_webhook.delete()
        return JsonResponse({"message": "Webhook deleted successfully"}, status=status.HTTP_200_OK)


class ClientDetailView(APIView):
    def delete(self, request, pk):
        try:
            client_detail = ClientDetails.objects.get(pk=pk)
        except ClientDetails.DoesNotExist:
            return JsonResponse({"message": "Data Not Found"}, status=status.HTTP_404_NOT_FOUND)

        client_detail.delete()
        return JsonResponse({"message": "Client deleted successfully"}, status=status.HTTP_200_OK)

def processOrder(webhook_data):
    obj = CustomCache.get(ttuser_session_key)    
    if not webhook_data:
        return None

    data = webhook_data[0]
    unique_code = data.get('unique_code')
    trading_json = data.get('trading_json')

    try:
        webhook_detail = WebhookDetails.objects.get(webhook_unique_code=unique_code)
        if not webhook_detail.is_active:
            return None
        webhook_detail.trading_json = trading_json
        webhook_detail.save()

        WebhookOrderDetails.objects.create(
            webhook_details=webhook_detail,
            trading_json=trading_json
        )

        clients_json = trading_json.get("clients")
        
        if isinstance(clients_json, dict) and clients_json:  
            logger.info("Using clients from payload")
            for client_id, qty in clients_json.items():
                try:
                    order_details = {
                        "Symbol": trading_json["symbol"],
                        "Scripcode": ManipulationData.ScripcodeBySymbol(
                            trading_json["symbol"], trading_json["exchange"]
                        ),
                        "Exchange": ManipulationData.exchange_with_cm_or_fo(
                            trading_json["symbol"], trading_json["exchange"]
                        ),
                        "LotSize": 1,
                        "OrderType": "MARKET",
                        "ProductType": ManipulationData.product_type(
                            trading_json["product_type"]
                        ),
                        "OrderSide": trading_json["order_side"],
                        "Quantity": int(qty),
                        "LimitPrice": 0.0,
                        "SLTriggerPrice": 0.0,
                        "OverNightSL": "OFF",
                    }
                    print("order_details (payload):", client_id, order_details)
                    obj.place_order({client_id: order_details})
                except Exception as e:
                    logger.exception(f"Order placement failed for client {client_id} from payload", e)

        else:
            logger.info("No clients in payload, using DB clients")
            clients = ClientDetails.objects.filter(webhook_details=webhook_detail)
            for client in clients:
                try:
                    qty = (
                        trading_json.get("quantity")
                        if trading_json.get("quantity", 0) > 0
                        else client.quantity
                    )
                    order_details = {
                        "Symbol": trading_json["symbol"],
                        "Scripcode": ManipulationData.ScripcodeBySymbol(
                            trading_json["symbol"], trading_json["exchange"]
                        ),
                        "Exchange": ManipulationData.exchange_with_cm_or_fo(
                            trading_json["symbol"], trading_json["exchange"]
                        ),
                        "LotSize": 1,
                        "OrderType": "MARKET",
                        "ProductType": ManipulationData.product_type(
                            trading_json["product_type"]
                        ),
                        "OrderSide": trading_json["order_side"],
                        "Quantity": int(qty),
                        "LimitPrice": 0.0,
                        "SLTriggerPrice": 0.0,
                        "OverNightSL": "OFF",
                    }
                    print("order_details (DB):", client.client_id, order_details)
                    obj.place_order({client.client_id: order_details})
                except Exception as e:
                    logger.exception(f"Order placement failed for client {client.client_id} from DB", e)

        return True

    except Exception as e:
        logger.exception("processOrder error", e)
        return None

from datetime import datetime
class ManipulationData():

    def product_type(string: str) -> str:        
        product_mapping = {
            'intraday': 'MIS',
            'delivery': 'NRML'
        }        
        # Return the mapped value or the original string if not found
        return product_mapping.get(string, string)

        
    def exchange_with_cm_or_fo(strategy_name: str, exchange: str) -> str:
        """
        Determines the appropriate exchange type (CM or FO) based on the strategy name and exchange.        
        Args:
            strategy_name (str): The name of the trading strategy.
            exchange (str): The exchange (e.g., 'NSE', 'BSE').

        Returns:
            str: The modified exchange type ('NSEFO', 'BSEFO', 'NSECM', 'BSECM'), or the original exchange if no match is found.
        """
        if any(keyword in strategy_name for keyword in [' PE ', ' CE ', ' FUT ']):
            if exchange == 'NSE':
                return 'NSEFO'
            elif exchange == 'BSE':
                return 'BSEFO'
        elif exchange == 'NSE':
            return 'NSECM'
        elif exchange == 'BSE':
            return 'BSECM'
        
        return exchange

        
    def ScripcodeBySymbol(strategy_name:str, exchange:str)->int:
        """
        Returns the corresponding scripcode for the given input strategy_name.
            'TATAPOWER' -> 500400
        """
        exchange:str = exchange[0].upper()
        query = f"""
            SELECT Scripcode FROM scripbook 
            WHERE name = '{strategy_name}' AND Exch = '{exchange}';
        """
        with create_engine(f'sqlite:///{BASE_DIR / "db.sqlite3"}').connect() as connection:
            result = connection.execute(text(query)).scalar()
            
            if result:
                response = result
            else:
                response = None
        return response
    
    def tradingSymbleByFutureSymble(name:str, exchange:str, exchangeType:str)->str:

        exchange_mapping = {
            'MCX': 'M',
            'NSE': 'N',
            'BSE': 'B'
        }
        exchange_code = exchange_mapping.get(exchange)

        ticker ='CRUDEOILM1!'
        full_name = ticker.replace('1!', '')
        query = f"""
            SELECT * FROM scripbook 
            WHERE Exch = '{exchange_code}' 
            AND ExchType = 'D' 
            AND CpType = 'XX'
            AND Name LIKE '{full_name}%';
        """
        with create_engine(f'sqlite:///{BASE_DIR / "db.sqlite3"}').connect() as connection:
            result = connection.execute(text(query)).fetchall()
            
            keys = ["index", "Exch", "ExchType", "Scripcode", "Name", "Series", "Expiry", "CPType", "StrikeRate", "ISIN", "LotSize", "FullName"]
            response_list = [dict(zip(keys, ((value if value is not None else "NA") for value in row))) for row in result]
        
        current_date = datetime.now().date()
        nearest_expiry = min(response_list, key=lambda x: abs(datetime.strptime(str(x["Expiry"]), "%Y%m%d").date() - current_date))
        nearest_expiry_data = {
            "Name": nearest_expiry["Name"],
            "Scripcode": nearest_expiry["Scripcode"],
            "Expiry": nearest_expiry["Expiry"]
        }
        
        return Response({'message': 'Nearest Expiry Data', 'data': nearest_expiry_data}, status=status.HTTP_200_OK)