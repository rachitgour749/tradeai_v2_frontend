import re
import traceback
import logging
import datetime
from django.http import JsonResponse
from django.utils.decorators import method_decorator
from django.views.decorators.csrf import csrf_exempt
from rest_framework.views import APIView
from TTTFEPS.settings import BASE_DIR
from sqlalchemy import text
from sqlalchemy.engine import create_engine
import re
from DillSerializer import CustomCache
from TTTFEPS.settings import ttuser_session_key
from TTTFEPS.settings import BASE_DIR
from sqlalchemy import text
from sqlalchemy.engine import create_engine

logger = logging.getLogger(__name__)
from offline_clients.models import OfflineClient
from offline_clients.views import SendMail

import threading
from rest_framework.response import Response
import pandas as pd
import threading
from django.db import connection
from django.utils import timezone
from .models import OrderEvent, OrderRecord


class OrderView(APIView):
    @method_decorator(csrf_exempt)
    def dispatch(self, *args, **kwargs):
        return super().dispatch(*args, **kwargs)
    

    def send_order_confirmation_email(self, client_data, obj):
        emails = []
        for client_code, order_info in client_data.items():
            try:
                offline_client = OfflineClient.objects.get(clientCode=client_code)
                email = offline_client.email
                receiver_name = offline_client.clientName
                broker = offline_client.brokerName
            except OfflineClient.DoesNotExist:
                try:
                    email = obj.all_accounts[client_code].email
                    receiver_name = obj.all_accounts[client_code].client_formal_name
                    broker = obj.all_accounts[client_code].Broker
                except KeyError:      
                    print(f"Email not found for client code: {client_code}")
                    continue    
                except AttributeError:
                    print(f"Attribute missing for client code: {client_code}")
                    continue          
            emails.append((email, receiver_name, broker, client_code, order_info))
        
        for email, receiver_name, broker, client_code, order_info in emails:
            success = SendMail.send_email(
                receiver_email=email,
                receiver_name=receiver_name,
                broker=broker,
                client_id=client_code,
                order_details=[order_info]
            )
            if not success:
                print(f"Failed to send email to {email} for client code: {client_code}")
    def post(self, request, *args, **kwargs):  # place order
        try:
            obj = CustomCache.get(ttuser_session_key)
            if not obj.all_accounts:
                returning_resp = {'message': 'Session Expired', 'data': None, 'error': False, 'status': 'failed',
                                  'method': 'POST'}
                return JsonResponse(returning_resp, status=400)
            
            client_data = request.data
            threading.Thread(target=self.send_order_confirmation_email, args=(client_data, obj)).start()            
            resp = obj.place_order(request.data)            
            returning_resp = {'message': 'Order Placement Status', 'data': resp, 'error': False, 'status': 'success',
                              'method': 'POST'}
            return JsonResponse(returning_resp, status=200)
        except Exception:
            trcbk = traceback.format_exc()
            logger.warning(f'{trcbk} - {datetime.datetime.now()}')
            returning_resp = {'message': trcbk, 'data': None, 'error': True, 'status': 'error',
                              'method': 'POST'}            
            return JsonResponse(returning_resp, status=500)

    def put(self, request, *args, **kwargs):  # modify Order
        try:
            obj = CustomCache.get(ttuser_session_key)
            if obj is None:
                returning_resp = {'message': 'Session Expired', 'data': None, 'error': False, 'status': 'failed',
                                  'method': 'PUT'}
                return JsonResponse(returning_resp, status=400)
            resp = obj.modify_order(request.data)
            returning_resp = {'message': 'Order Modification Status', 'data': resp, 'error': False, 'status': 'success',
                              'method': 'PUT'}
            return JsonResponse(returning_resp, status=200)
        except Exception:
            trcbk = traceback.format_exc()
            logger.warning(f'{trcbk} - {datetime.datetime.now()}')
            print(trcbk)
            returning_resp = {'message': trcbk, 'data': None, 'error': True, 'status': 'error',
                              'method': 'PUT'}
            return JsonResponse(returning_resp, status=500)

    def delete(self, request, *args, **kwargs):  # cancel order
        try:
            obj = CustomCache.get(ttuser_session_key)
            if obj is None:
                returning_resp = {'message': 'Session Expired', 'data': None, 'error': False, 'status': 'failed',
                                  'method': 'DELETE'}
                return JsonResponse(returning_resp, status=400)
            resp = obj.cancel_order(request.data)
            returning_resp = {'message': 'Order Cancellation Status', 'data': resp, 'error': False, 'status': 'success',
                              'method': 'DELETE'}
            return JsonResponse(returning_resp, status=200)
        except Exception:
            trcbk = traceback.format_exc()
            logger.warning(f'{trcbk} - {datetime.datetime.now()}')
            returning_resp = {'message': traceback.format_exc(), 'data': None, 'error': True, 'status': 'error',
                              'method': 'DELETE'}
            return JsonResponse(returning_resp, status=500)

class OrderViewDetails(APIView):
    @method_decorator(csrf_exempt)
    def dispatch(self, *args, **kwargs):
        return super().dispatch(*args, **kwargs)

    def post(self, request, *args, **kwargs):
        try:
            obj = CustomCache.get(ttuser_session_key)
            print(obj)
            clientId = request.data.get('clientId')
            orderId = request.data.get('orderId')
            if obj is None:
                returning_resp = {'message': 'Session Expired', 'data': None, 'error': False, 'status': 'failed',
                                  'method': 'POST'}
                return JsonResponse(returning_resp, status=400)
            resp = obj.order_history_v2(clientId, orderId)
            returning_resp = {'message': 'Order Status', 'data': resp, 'error': False, 'status': 'success',
                              'method': 'POST'}
            return JsonResponse(returning_resp, status=200)
        except Exception:
            trcbk = traceback.format_exc()
            logger.warning(f'{trcbk} - {datetime.datetime.now()}')
            returning_resp = {'message': trcbk, 'data': None, 'error': True, 'status': 'error',
                              'method': 'POST'}
            print(trcbk)
            return JsonResponse(returning_resp, status=500)
        

class OrderSquareOffView(APIView):
    @method_decorator(csrf_exempt)
    def dispatch(self, *args, **kwargs):
        return super().dispatch(*args, **kwargs)
    
    def post(self,request, *args, **kwargs):
        try:
            obj = CustomCache.get(ttuser_session_key)            
            if not obj.all_accounts:
                print("Session Expired", obj.all_accounts)
                returning_resp = {'message': 'Session Expired', 'data': None, 'error': False, 'status': 'failed',
                                  'method': 'POST'}
                return JsonResponse(returning_resp, status=400)
            
            client_data = request.data
            # threading.Thread(target=self.send_order_confirmation_email, args=(client_data, obj)).start()
            resp = obj.square_off(request.data)
            returning_resp = {'message': 'Order Placement Status', 'data': resp, 'error': False, 'status': 'success',
                              'method': 'POST'}
            return JsonResponse(returning_resp, status=200)
        except Exception:
            trcbk = traceback.format_exc()
            logger.warning(f'{trcbk} - {datetime.datetime.now()}')
            returning_resp = {'message': trcbk, 'data': None, 'error': True, 'status': 'error',
                              'method': 'POST'}            
            return JsonResponse(returning_resp, status=500)
        
class ConvertPosition(APIView):
    @method_decorator(csrf_exempt)
    def dispatch(self, *args, **kwargs):
        return super().dispatch(*args, **kwargs)

    def post(self, request, *args, **kwargs):
        try:
            obj = CustomCache.get(ttuser_session_key)
            if not obj or not obj.all_accounts:
                print("Session Expired", getattr(obj, 'all_accounts', None))
                returning_resp = {
                    'message': 'Session Expired',
                    'data': None,
                    'error': True,
                    'status': 'failed',
                    'method': 'POST'
                }
                return JsonResponse(returning_resp, status=400)

            client_data = request.data
            print("client data", client_data)

            resp = obj.convert_positions(client_data)
            print("response", resp)

            returning_resp = {
                'message': 'Order conversion status',
                'data': resp,
                'error': False,
                'status': 'success',
                'method': 'POST'
            }
            return JsonResponse(returning_resp, status=200)

        except Exception:
            trcbk = traceback.format_exc()
            logger.warning(f'{trcbk} - {datetime.datetime.now()}')
            returning_resp = {
                'message': trcbk,
                'data': None,
                'error': True,
                'status': 'error',
                'method': 'POST'
            }
            return JsonResponse(returning_resp, status=500)




class UploadOrderFileView(APIView):
    def post(self, request):
        file = request.FILES.get("file")
        if not file:
            return Response({"error": "No file uploaded"}, status=200)

        try:
            df = pd.read_csv(file) if file.name.endswith(".csv") else pd.read_excel(file)
        except Exception:
            return Response({"error": "Invalid file format"}, status=200)

        # Step 1: Column Validation
        expected_columns = [
            "Client ID", "Orderside", "Order Type", "Product Type",
            "Exchange", "Symbol", "Quantity", "Price/Limit Price", "Sltrigger-price"
        ]

        actual_columns = [col.strip() for col in df.columns]
        missing_columns = [col for col in expected_columns if col not in actual_columns]
        extra_columns = [col for col in actual_columns if col not in expected_columns]

        if missing_columns or extra_columns:
            return Response({
                "error": "Invalid Excel File",
                "missing_columns": missing_columns,
                "extra_columns": extra_columns,
                "expected_columns": expected_columns,
                "received_columns": actual_columns
            }, status=200)

        # Step 2: Rename Columns
        column_mapping = {
            "Client ID": "clientId",
            "Orderside": "orderside",
            "Order Type": "ordertype",
            "Product Type": "Product Type",
            "Exchange": "exchange",
            "Symbol": "symbol",
            "Quantity": "Quantity",
            "Price/Limit Price": "price",
            "Sltrigger-price": "sltriggerprice",
        }

        df.rename(columns={k: v for k, v in column_mapping.items() if k in df.columns}, inplace=True)
        df.fillna('', inplace=True)

        # Step 3: Value Validations
        invalid_rows = []
        valid_ordersides = {"BUY", "SELL"}
        valid_ordertypes = {"LIMIT", "MARKET", "SLL", "SLM"}
        valid_producttypes = {"DELIVERY", "INTRADAY"}
        valid_exchanges = {"NSE", "BSE", "MCX"}

        for index, row in df.iterrows():
            row_number = index + 2  # Excel-like row number
            if str(row["orderside"]).strip().upper() not in valid_ordersides:
                invalid_rows.append(f"Row {row_number}: Invalid Orderside '{row['orderside']}'")
            if str(row["ordertype"]).strip().upper() not in valid_ordertypes:
                invalid_rows.append(f"Row {row_number}: Invalid Order Type '{row['ordertype']}'")
            if str(row["Product Type"]).strip().upper() not in valid_producttypes:
                invalid_rows.append(f"Row {row_number}: Invalid Product Type '{row['Product Type']}'")
            if str(row["exchange"]).strip().upper() not in valid_exchanges:
                invalid_rows.append(f"Row {row_number}: Invalid Exchange '{row['exchange']}'")

        if invalid_rows:
            return Response({
                "error": "Data validation failed",
                "details": invalid_rows
            }, status=200)

        # Step 4: Data Cleaning
        cleaned_data = df.to_dict(orient='records')
        exchange_map = {"NSE": "N", "BSE": "B", "MCX": "M"}
        dealer_id = request.data.get("dealer_id", "anonymous")
        event = OrderEvent.objects.create(uploaded_by=dealer_id, total_orders=len(cleaned_data))

        for row in cleaned_data:
            symbol = row.get("symbol", "").strip()
            exchange_raw = row.get("exchange", "").strip().upper()
            exchange = exchange_map.get(exchange_raw, "")
            scripcode = 0
            lotsize = 1

            engine = create_engine(f'sqlite:///{BASE_DIR / "db.sqlite3"}')

            if symbol and exchange:
                query = text("""
                    SELECT Scripcode, LotSize FROM scripbook
                    WHERE UPPER(Name) = UPPER(:symbol) AND Exch = :exchange
                    LIMIT 1
                """)
                with engine.connect() as connection:
                    result = connection.execute(query, {"symbol": symbol, "exchange": exchange}).fetchone()
                    if result:
                        scripcode, lotsize = result

            row["scripcode"] = scripcode
            row["lotsize"] = lotsize

        return Response({
            "message": "File uploaded and orders stored.",
            "event_id": event.event_id,
            "data": cleaned_data
        }, status=200)


class PlaceOrdersFromFileView(APIView):
    def post(self, request, *args, **kwargs):
        try:
            obj = CustomCache.get(ttuser_session_key)
            if not obj or not obj.all_accounts:
                return JsonResponse({
                    'message': 'Session Expired',
                    'data': None,
                    'error': False,
                    'status': 'failed',
                    'method': 'POST'
                }, status=400)

            client_data = request.data.get("orders", request.data)
            event_id = request.data.get("event_id")

            if not isinstance(client_data, dict):
                return JsonResponse({
                    'message': 'Invalid data format, expected dict with list of orders per client',
                    'data': None,
                    'error': True,
                    'status': 'error',
                    'method': 'POST'
                }, status=400)

            try:
                event = OrderEvent.objects.get(event_id=event_id)
            except OrderEvent.DoesNotExist:
                return JsonResponse({
                    'message': f'Invalid or missing event_id: {event_id}',
                    'error': True,
                    'status': 'error',
                    'method': 'POST'
                }, status=400)

            buy_orders_dict = {}
            sell_orders_dict = {}

            for client_id, orders_list in client_data.items():
                if isinstance(orders_list, dict):
                    orders_list = [orders_list]
                elif not isinstance(orders_list, (list, tuple)):
                    continue

                for order in orders_list:
                    if not isinstance(order, dict):
                        continue

                    order_side = order.get("OrderSide", "").upper()
                    if order_side == "BUY":
                        buy_orders_dict.setdefault(client_id, []).append(order)
                    elif order_side == "SELL":
                        sell_orders_dict.setdefault(client_id, []).append(order)

            # BUY ORDERS
            buy_responses = []
            for client_id, orders in buy_orders_dict.items():
                for order in orders:
                    try:
                        product_type = order.get("ProductType", "").upper()
                        symbol = order.get("Symbol", "").upper().strip()
                        exchange = order.get("Exchange", "").upper()

                        if product_type == "INTRADAY":
                            order["ProductType"] = "MIS"

                        if product_type == "DELIVERY":
                            order["ProductType"] = "NRML"

                        if exchange == "MCX":
                            order["Exchange"] = "MCXFO"
                           
                        from client.models import clientsDetails

                        client = clientsDetails.objects.filter(client_id=client_id).first()
                        broker = client.broker.upper() if client and client.broker else ""
                        exchange = order.get("Exchange", "").upper()
                        symbol = order.get("Symbol", "").upper().strip()
                        symbol_prefix = symbol.split(" ")[0]
                        exchange = order.get("Exchange", "").upper()
                        fno_keywords = ["NIFTY", "FINNIFTY", "BANKNIFTY", "MIDCPNIFTY", "SENSEX", "BANKEX", "SENSEX50"] 
                        if broker == "IIFL" or broker == "ANGELONE":
                            if exchange == "NSE":
                                order["Exchange"] = "NSECM"
                            elif exchange == "BSE":
                                order["Exchange"] = "BSECM"
                                                           
                        if symbol_prefix in fno_keywords:
                                if exchange == "NSE":
                                    order["Exchange"] = "NSEFO"
                                elif exchange == "BSE":
                                    order["Exchange"] = "BSEFO"

                        response = obj.place_order({client_id: order})
                        responses = response if isinstance(response, list) else [response]
                        print(f"Response for client {client_id}: {responses}")
                        for res in responses:
                            client_id_from_res = res.get("clientID", client_id)
                            app_order_id = res.get("appOrderID")
                            status = res.get("status", "failed")
                            message = res.get("message", "No message")
                            used_proxy = res.get("usedProxyIP")

                            buy_responses.append({
                                "clientID": client_id_from_res,
                                "appOrderID": app_order_id,
                                "status": status,
                                "message": message,
                                "usedProxyIP": used_proxy
                            })

                            OrderRecord.objects.create(
                                event=event,
                                client_id=client_id_from_res,
                                symbol=order.get("Symbol"),
                                exchange=order.get("Exchange"),
                                scripcode=order.get("Scripcode"),
                                order_side=order.get("OrderSide"),
                                order_type=order.get("OrderType"),
                                quantity=order.get("Quantity"),
                                price=order.get("LimitPrice"),
                                sl_trigger_price=order.get("SLTriggerPrice"),
                                product_type=order.get("ProductType"),
                                status=status,
                                message=message,
                                app_order_id=app_order_id,
                                placed_at=timezone.now()
                            )
                    except Exception as e:
                        buy_responses.append({
                            "clientID": client_id,
                            "appOrderID": None,
                            "status": "EXCEPTION",
                            "message": str(e)
                        })

            # SELL ORDERS (square off)
            sell_responses = []
            for client_id, orders in sell_orders_dict.items():
                for order in orders:
                    try:
                        product_type = order.get("ProductType", "").upper()
                        exchange = order.get("Exchange", "").upper()
                        if product_type == "INTRADAY":
                            order["ProductType"] = "MIS"

                        elif product_type == "DELIVERY":
                            order["ProductType"] = "NRML"

                        if exchange == "MCX":
                            order["Exchange"] = "MCXFO"

                        from client.models import clientsDetails

                        client = clientsDetails.objects.filter(client_id=client_id).first()
                        broker = client.broker.upper() if client and client.broker else ""
                        exchange = order.get("Exchange", "").upper()
                        symbol = order.get("Symbol", "").upper().strip()
                       
                        exchange = order.get("Exchange", "").upper()
                        fno_keywords = ["NIFTY", "FINNIFTY", "BANKNIFTY", "MIDCPNIFTY", "SENSEX", "BANKEX", "SENSEX50", 'CRUDEOIL','CRUDEOILM', 'NATURALGAS', 'GOLD', 'SILVER', 'COPPER', 'ZINC', 'NICKEL', 'LEAD', 'ALUMINIUM']
                        symbol_prefix = symbol.split(" ")[0]
                        if broker == "IIFL" or broker == "ANGELONE":
                            if exchange == "NSE":
                                order["Exchange"] = "NSECM"
                            elif exchange == "BSE":
                                order["Exchange"] = "BSECM"
                                                           
                        if symbol_prefix in fno_keywords:
                                if exchange == "NSE":
                                    order["Exchange"] = "NSEFO"
                                elif exchange == "BSE":
                                    order["Exchange"] = "BSEFO"
                        
                                s = symbol.replace(" ", "")
                                # Shorten year (2025 -> 25)
                                s = re.sub(r'(\d{2})(\d{2})(CE|PE)', r'\2\3', s)

                                match = re.match(rf'({symbol_prefix})(\d{{2}}[A-Z]{{3}})(\d{{2}})(CE|PE)(\d+)\.?(\d+)?', s)
                                if match:
                                    prefix, month, year, opt_type, strike, _ = match.groups()
                                    s = f"{prefix}{month}{year}{strike}{opt_type}"
                                order["Symbol"] = s

                                

                        if broker == "ANGELONE" and symbol_prefix not in fno_keywords and not symbol.endswith("-EQ"):
                            symbol += "-EQ"
                            order["Symbol"] = symbol

                        

                        qty = int(order.get("Quantity", 0))
                        lot_size = int(order.get("LotSize", 1)) 

                        if broker == "IIFL":
                            if exchange == "MCXFO":
                                order["Quantity"] = qty
                            else:
                                 order["Quantity"] = qty * lot_size
                        else:
                            order["Quantity"] = qty * lot_size
                        

                        response = obj.square_off({client_id: order})
                        responses = response if isinstance(response, list) else [response]

                        for res in responses:
                            if isinstance(res, dict) and "clientID" in res:
                                client_id_from_res = res.get("clientID", client_id)
                                app_order_id = res.get("appOrderID")
                                status = res.get("status", "failed")
                                message = res.get("message", "No message")

                                sell_responses.append({
                                    "clientID": client_id_from_res,
                                    "appOrderID": app_order_id,
                                    "status": status,
                                    "message": message
                                })

                                OrderRecord.objects.create(
                                    event=event,
                                    client_id=client_id_from_res,
                                    symbol=order.get("Symbol"),
                                    exchange=order.get("Exchange"),
                                    scripcode=order.get("Scripcode"),
                                    order_side=order.get("OrderSide"),
                                    order_type=order.get("OrderType"),
                                    quantity=order.get("Quantity"),
                                    price=order.get("LimitPrice"),
                                    sl_trigger_price=order.get("SLTriggerPrice"),
                                    product_type=order.get("ProductType"),
                                    status=status,
                                    message=message,
                                    app_order_id=app_order_id,
                                    placed_at=timezone.now()
                                )
                            else:
                                sell_responses.append({
                                    "clientID": client_id,
                                    "appOrderID": None,
                                    "status": "ERROR",
                                    "message": "Invalid response format from square_off"
                                })
                    except Exception as e:
                        sell_responses.append({
                            "clientID": client_id,
                            "appOrderID": None,
                            "status": "EXCEPTION",
                            "message": str(e)
                        })

            return JsonResponse({
                'message': f'Order placement triggered for event_id {event_id}',
                'data': {
                    'event_id': event_id,
                    'buy_order_responses': buy_responses,
                    'sell_order_responses': sell_responses
                },
                'error': False,
                'status': 'success',
                'method': 'POST'
            }, status=200)

        except Exception:
            trcbk = traceback.format_exc()
            logger.warning(f'{trcbk} - {datetime.datetime.now()}')
            return JsonResponse({
                'message': trcbk,
                'data': None,
                'error': True,
                'status': 'error',
                'method': 'POST'
            }, status=500)
