import traceback
from django.utils import timezone
from django.http import JsonResponse
from django.utils.decorators import method_decorator
from django.views.decorators.csrf import csrf_exempt
# from rest_framework.response import Response
from django.db import IntegrityError
from rest_framework.views import APIView
from .models import BasketMaster, BasketDetail, BasketWithClient, BasketOrder,BasketStockDetail 
from DillSerializer import CustomCache
from TTTFEPS.settings import ttuser_session_key
from .serializers import *
import logging
import datetime
from rest_framework.generics import RetrieveAPIView
from rest_framework.response import Response
from django.db.models import Q
from rest_framework import status

logger = logging.getLogger(__name__)

class Basket(APIView):
    @method_decorator(csrf_exempt)
    def dispatch(self, *args, **kwargs):
        return super().dispatch(*args, **kwargs)

    def post(self, request, *args, **kwargs):
        try:
            obj = CustomCache.get(ttuser_session_key)
            if obj is None:
                returning_resp = {'message': 'Session Expired', 'data': None, 'error': False, 'status': 'failed',
                                  'method': 'POST'}
                return JsonResponse(returning_resp, status=400)
            orders_data = request.data.get('orders', {})
            basket_id = request.data.get('basket_id')
            basket_status = request.data.get('basket_status')
            is_spread_limit_set = request.data.get('is_spread_limit_set', False)
            spread_limit = request.data.get('Spread_Limit', None)

            orders_list = []
            for order_id, order_data in orders_data.items():
                if isinstance(order_data, list):
                    for order_details in order_data:
                        orders_list.append({order_id: order_details})
                else:
                    orders_list.append({order_id: order_data})
            #add data in bucketOrder
            resp = []
            try:
                basket_master = BasketMaster.objects.get(id = basket_id)
                if basket_master.type == 'futureAndOptions' and spread_limit and is_spread_limit_set:
                    basket_master.status = "pending"

                else:
                    basket_master.status = request.data.get('basket_status', 'draft')
                basket_master.status = basket_status
                basket_master.is_spread_limit_set = is_spread_limit_set
                basket_master.spread_limit = spread_limit
                basket_master.save()
                if basket_master.type == 'cashAndEquity':

                    for order_data in orders_list:
                        for client_id, order_details in order_data.items():

                            existing_order = BasketOrder.objects.filter(
                                        basket_master=basket_master,
                                        client_id=client_id,
                                        symbol=order_details.get('Symbol')
                                    ).first()
                            if existing_order:
                                if basket_master.status != 'draft':
                                    response = obj.place_order({client_id: order_details})
                                    orderId = response.get('appOrderID')    
                                    existing_order.OrderId = orderId
                                    existing_order.save()
                                    resp.append(orderId)
                                else:
                                    existing_order.quantity = order_details.get('Quantity')
                                    existing_order.save()

                            else:
                                order_instance = BasketOrder(
                                    basket_master=basket_master,
                                    client_id=client_id,
                                    order_side=order_details.get('OrderSide'),
                                    symbol=order_details.get('Symbol'),
                                    quantity=order_details.get('Quantity'),
                                    limit_price=order_details.get('LimitPrice'),
                                    sl_trigger_price=order_details.get('SLTriggerPrice'),
                                    exchange=order_details.get('Exchange'),
                                    lot_size=order_details.get('LotSize'),
                                    scrip_code=order_details.get('Scripcode'),
                                    product_type=order_details.get('ProductType'),
                                    order_type=order_details.get('OrderType'),
                                    OrderId=order_details.get('OrderId', ''),
                                    LTP=order_details.get('LTP'),
                                    buy_price=order_details.get('BuyPrice'),
                                )

                                if basket_master.status != 'draft':
                                    response = obj.place_order({client_id: order_details})
                                    appOrderID = response.get('appOrderID')
                                    resp.append(appOrderID)
                                    #order_id = orderId[0].get(client_id, '')
                                    order_instance.OrderId = appOrderID                                  
                                    
                                order_instance.save()
                # elif basket_master.type == 'futureAndOptions':
                elif basket_master.type == 'futureAndOptions':
                    # New logic for future and options orders
                    for order_data in orders_list:
                        for client_id, order_details in order_data.items():
                            order_instance = BasketOrder(
                                basket_master=basket_master,
                                client_id=client_id,
                                order_side=order_details.get('OrderSide'),
                                symbol=order_details.get('Symbol'),
                                quantity=order_details.get('Quantity'),
                                limit_price=order_details.get('LimitPrice'),
                                sl_trigger_price=order_details.get('SLTriggerPrice'),
                                exchange=order_details.get('Exchange'),
                                lot_size=order_details.get('LotSize'),
                                scrip_code=order_details.get('Scripcode'),
                                product_type=order_details.get('ProductType'),
                                order_type=order_details.get('OrderType'),
                                OrderId=order_details.get('OrderId', ''),  # Set OrderId as needed
                                LTP=order_details.get('LTP'),
                                buy_price=order_details.get('BuyPrice'),
                            )
                            # print("her")
                            # if not spread_limit:  # Check if spread_limit does NOT exist
                            #     orderId = obj.place_order({client_id: order_details})  # Place the order
                            #     order_id = orderId[0].get(client_id, '')
                            #     order_instance.OrderId = order_id
                            #     order_instance.save()  # Save the order instance
                            # elif  spread_limit and  is_spread_limit_set:
                            #     # order_instance.status = 'pending'
                            #     #order should saved
                            #     order_instance.save()
                            #     return JsonResponse({'message': 'All data inserted into F&O basket', 'success': True}, status=200)


                        #    elif spread_limit:  # If spread limit exists, do not place an order
                            #  return JsonResponse({'message': 'All data inserted into F&O basket', 'success': True}, status=200)

                    return JsonResponse({'message': 'Orders placed successfully', 'data': resp, 'success': True}, status=200)


                else:
                    pass
            except Exception as e:
                logger.warning(f'{e} - {datetime.datetime.now()}')
            # resp = obj.basket_order(orders_list)
            returning_resp = {'message': 'Basket Order Placement Status', 'data1': resp, 'error': False,
                              'status': 'success',
                              'method': 'POST'}
            return JsonResponse(returning_resp, status=200)
        except Exception:
            tr = traceback.format_exc()
            print(tr)
            returning_resp = {'message': tr, 'data': None, 'error': True, 'status': 'error',
                              'method': 'POST'}
            return JsonResponse(returning_resp, status=500)


# crud api for BasketMaster
class BasketMasterApi(APIView):
    @method_decorator(csrf_exempt)
    def dispatch(self, *args, **kwargs):
        return super().dispatch(*args, **kwargs)

    def get(self, request, *args, **kwargs):
        try:
            basket_type = request.GET.get('type')
            if basket_type and basket_type not in ['cashAndEquity', 'futureAndOptions']:
                raise ValueError("Invalid type provided. Allowed types are 'cashAndEquity' and 'futureAndOptions'.")
            if basket_type:
                obj = BasketMaster.objects.filter(type=basket_type).order_by('-created_date')
            else:
                obj = BasketMaster.objects.all().order_by('-created_date')
            for basket in obj:
                if basket.type == "futureAndOptions":
                    # print(f"{basket.id} ,{basket.status}")
                    updateBasket.process_update(basket)

            returning_resp = {'message': 'Records Fetched', 'data': list(obj.values()), 'error': False,
                              'status': 'success',
                              'method': 'GET'}
            return JsonResponse(returning_resp, status=200)
        except ValueError as ve:
            returning_resp = {'message': str(ve), 'data': None, 'error': True, 'status': 'error',
                              'method': 'GET'}
            return JsonResponse(returning_resp, status=400)
        except Exception:
            tr = traceback.format_exc()
            returning_resp = {'message': tr, 'data': None, 'error': True, 'status': 'error',
                              'method': 'GET'}
            return JsonResponse(returning_resp, status=500)

    def post(self, request, *args, **kwargs):
        try:
            name = request.data.get('name')
            weightage = request.data.get('weightage')
            weightage_type = request.data.get('weightage_type')
            used_margin = request.data.get('used_margin')
            created_by = request.data.get('created_by')
            created_date = timezone.now()
            modified_by = request.data.get('modified_by')
            modified_date = timezone.now()
            status = request.data.get('status')
            type_basket = request.data.get('type')
            basket_type = request.data.get('basket_type')  # New field
            is_spread_limit_set = request.data.get('is_spread_limit_set', False)  # New field
            spread_limit = request.data.get('spread_limit', None)  # New field

            if all([id, name, created_by, created_date, modified_by,
                    modified_date]) is False:
                returning_resp = {'message': 'All fields are required', 'data': None, 'error': False,
                                  'status': 'failed',
                                  'method': 'POST'}
                return JsonResponse(returning_resp, status=400)
            obj = BasketMaster.objects.create(
                name=name,
                weightage=weightage,
                weightage_type=weightage_type,
                used_margin=used_margin,
                created_by=created_by,
                created_date=created_date,
                modified_by=modified_by,
                modified_date=modified_date,
                status = status,
                type = type_basket,
                basket_type=basket_type , # Save new field
                is_spread_limit_set=is_spread_limit_set,  # Save new field
                spread_limit=spread_limit  # Save new field changes
                )
            obj.save()
            # resp = basket_serializer.s(obj)
            serializer = BasketMasterSerializer(obj)
            returning_resp = {'message': 'Basket saved successfully', 'data': serializer.data, 'error': False, 'status': 'success',
                              'method': 'POST'}
            return JsonResponse(returning_resp, status=200)
        except IntegrityError:
            tr = traceback.format_exc()
            logger.warning(f'{tr} - {datetime.datetime.now()}')
            returning_resp = {'message': 'Name already Exists', 'data': None, 'error': False, 'status': 'failed',
                              'method': 'POST'}
            return JsonResponse(returning_resp, status=400)
        except Exception:
            tr = traceback.format_exc()
            logger.warning(f'{tr} - {datetime.datetime.now()}')
            print(tr)

            returning_resp = {'message': tr, 'data': None, 'error': True, 'status': 'error',
                              'method': 'POST'}
            return JsonResponse(returning_resp, status=500)

    def put(self, request, *args, **kwargs):
        try:
            name = request.data.get('name')
            if name is None:
                returning_resp = {'message': 'name is required', 'data': None, 'error': False, 'status': 'failed',
                                  'method': 'PUT'}
                return JsonResponse(returning_resp, status=400)

            weightage = request.data.get('weightage')
            weightage_type = request.data.get('weightage_type')
            used_margin = request.data.get('used_margin')
            modified_by = request.data.get('modified_by')
            modified_date = timezone.now()
            obj = BasketMaster.objects.filter(name=name).get()

            obj.weightage = weightage or obj.weightage
            obj.weightage_type = weightage_type or obj.weightage_type
            obj.used_margin = used_margin or obj.used_margin
            obj.modified_by = modified_by or obj.modified_by
            obj.modified_date = modified_date
            basket_type = request.data.get('basket_type')  # New field
            if basket_type:
                obj.basket_type = basket_type
            obj.save()
            resp = basket_serializer.s(obj)
            # serializer = BasketMasterSerializer(obj)
            returning_resp = {'message': 'Record Updated', 'data': resp, 'error': False, 'status': 'success',
                              'method': 'PUT'}
            return JsonResponse(returning_resp, status=200)
        except Exception:
            tr = traceback.format_exc()
            print(tr)

            returning_resp = {'message': tr, 'data': None, 'error': True, 'status': 'error',
                              'method': 'PUT'}
            return JsonResponse(returning_resp, status=500)

    def delete(self, request, *args, **kwargs):
        try:
            name = request.data.get('name')
            if name is None:
                returning_resp = {'message': 'name is required', 'data': None, 'error': False, 'status': 'failed',
                                  'method': 'DELETE'}
                return JsonResponse(returning_resp, status=400)
            obj = BasketMaster.objects.filter(name=name).get()
            obj.delete()
            resp = basket_serializer.s(obj)
            returning_resp = {'message': 'Record Deleted', 'data': resp, 'error': False, 'status': 'success',
                              'method': 'DELETE'}
            return JsonResponse(returning_resp, status=200)
        except BasketMaster.DoesNotExist:
            tr = traceback.format_exc()
            print(tr)

            returning_resp = {'message': 'Basket DoesNotExist', 'data': None, 'error': False, 'status': 'failed',
                              'method': 'DELETE'}
            return JsonResponse(returning_resp, status=400)
        except Exception:
            tr = traceback.format_exc()

            returning_resp = {'message': tr, 'data': None, 'error': True, 'status': 'error',
                              'method': 'DELETE'}
            return JsonResponse(returning_resp, status=500)




# class BasketDetailApi(APIView):
#     @method_decorator(csrf_exempt)
#     def dispatch(self, *args, **kwargs):
#         return super().dispatch(*args, **kwargs)
#
#     def get(self, request, *args, **kwargs):
#         try:
#             obj = BasketDetail.objects.all()
#             print("values", obj.values())
#             returning_resp = {'message': 'Records Fetched', 'data': list(obj.values()), 'error': False,
#                               'status': 'success',
#                               'method': 'GET'}
#             return JsonResponse(returning_resp, status=200)
#         except Exception:
#             tr = traceback.format_exc()
#             print(tr)
#             returning_resp = {'message': tr, 'data': None, 'error': True, 'status': 'error',
#                               'method': 'GET'}
#             return JsonResponse(returning_resp, status=500)
#
#     def post(self, request, *args, **kwargs):


class BasketMasterDetailView(APIView):
    def get(self, request, pk):
        try:
            obj = CustomCache.get(ttuser_session_key)
            basket_master = BasketMaster.objects.get(pk=pk)
            if basket_master.type == 'cashAndEquity':
                all_orders = basket_master.basket_orders.all()
                basket_orders = basket_master.basket_orders.exclude(
                    Q(OrderId__isnull=True) | Q(OrderId__exact='') | Q(buy_price__isnull=False)
                )
                if obj:
                    for order in basket_orders:
                        orderDetails = (obj.order_history(order.client_id, order.OrderId))
                        if orderDetails and orderDetails[0] and 'OrderAverageTradedPrice' in orderDetails[0][0]:
                            average_traded_price = orderDetails[0][0]['OrderAverageTradedPrice']
                            print(f'{order.client_id}, OrderAverageTradedPrice: {average_traded_price}')
                            order.buy_price = average_traded_price
                            order.save()
                        else:
                            print(f'{order.client_id}, Order details not available or empty')
                serializer = BasketMasterSerializer(basket_master)
                unique_symbols = set(order.symbol for order in all_orders)
                response_data = serializer.data
                response_data['symbols'] = list(unique_symbols)
                return Response(response_data)
            else:
                serializer = BasketMasterSerializerWithFutureAndOptions(basket_master)
                try:
                    updateBasket.process_update(basket_master)
                except:
                    pass
                return Response(serializer.data)
        except BasketMaster.DoesNotExist:
            return Response({'error': 'BasketMaster not found'}, status=status.HTTP_404_NOT_FOUND)
        except Exception as e:
            logger.warning(f'{e} - {datetime.datetime.now()}')
            return Response({'error': 'Clients not Found'}, status=status.HTTP_404_NOT_FOUND)
    

    def post(self, request, pk):
        try:
            obj = CustomCache.get(ttuser_session_key)
            if obj is None:
                returning_resp = {
                    'message': 'Session Expired', 'data': None, 'error': False, 'status': 'failed',
                    'method': 'POST'
                }
                return JsonResponse(returning_resp, status=400)

            orders_data = request.data.get('orders', {})
            basket_status = request.data.get('basket_status')

            orders_list = []
            for order_id, order_data in orders_data.items():
                if isinstance(order_data, list):
                    for order_details in order_data:
                        orders_list.append({order_id: order_details})
                else:
                    orders_list.append({order_id: order_data})

            resp = []
            try:
                basket_master = BasketMaster.objects.get(id=pk)
                basket_master.status = basket_status
                basket_master.save()

                # Delete all existing orders related to this basket
                BasketOrder.objects.filter(basket_master=basket_master).delete()

                if basket_master.type == 'cashAndEquity':
                    for order_data in orders_list:
                        for client_id, order_details in order_data.items():
                            order_instance = BasketOrder(
                                basket_master=basket_master,
                                client_id=client_id,
                                order_side=order_details.get('OrderSide'),
                                symbol=order_details.get('Symbol'),
                                quantity=order_details.get('Quantity'),
                                limit_price=order_details.get('LimitPrice'),
                                sl_trigger_price=order_details.get('SLTriggerPrice'),
                                exchange=order_details.get('Exchange'),
                                lot_size=order_details.get('LotSize'),
                                scrip_code=order_details.get('Scripcode'),
                                product_type=order_details.get('ProductType'),
                                order_type=order_details.get('OrderType'),
                                LTP=order_details.get('LTP'),
                                buy_price=order_details.get('BuyPrice'),
                            )

                            if basket_master.status != 'draft':
                                response = obj.place_order({client_id: order_details})
                                appOrderID = response.get('appOrderID')
                                resp.append(appOrderID)
                                #order_id = orderId[0].get(client_id, '')
                                order_instance.OrderId = appOrderID
                            order_instance.save()
                elif basket_master.type == 'futureAndOptions':
                    print("in futureAndOptions")
                else:
                    pass
            except Exception as e:
                logger.warning(f'{e} - {datetime.datetime.now()}')

            returning_resp = {
                'message': 'Basket Order Placement Status', 'data1': resp, 'error': False, 'status': 'success',
                'method': 'POST'
            }
            return JsonResponse(returning_resp, status=200)
        except Exception:
            tr = traceback.format_exc()
            print(tr)
            returning_resp = {
                'message': tr, 'data': None, 'error': True, 'status': 'error',
                'method': 'POST'
            }
            return JsonResponse(returning_resp, status=500)

class BasketStockDetailAPIViews(APIView):
    @method_decorator(csrf_exempt)
    def dispatch(self, *args, **kwargs):
        return super().dispatch(*args, **kwargs)
    
    @method_decorator(csrf_exempt)
    def post(self, request, *args, **kwargs):
        try:
            stocks = request.data.get('stocks', {})
            basket_id = request.data.get('basket_id')
            basket_status = request.data.get('basket_status')

            if not basket_id or not basket_status:
                return Response({'message': 'Basket ID and Status are required'}, status=status.HTTP_400_BAD_REQUEST)
            basket_master = BasketMaster.objects.get(id = basket_id)
            if basket_master and basket_master.type == 'futureAndOptions':
                for stock in stocks:
                    stock['basket_master'] = basket_id

                    # Auto-detect item_exchange if not sent
                    if 'item_exchange' not in stock or not stock['item_exchange']:
                        commodity_prefixes = ['CRUDE', 'NATURALGAS', 'GOLD', 'SILVER', 'COPPER', 'ZINC', 'NICKEL', 'LEAD', 'ALUMINIUM']
                        symbol = stock['item_symbol'].upper()
                    if any(symbol.startswith(prefix) for prefix in commodity_prefixes):
                        stock['item_exchange'] = 'MCXFO'
                    elif symbol.startswith('SENSEX'):
                        stock['item_exchange'] = 'BSEFO'
                    else:
                        stock['item_exchange'] = 'NSEFO'


                    serializer = BasketStockDetailSerializer(data=stock)
                    if serializer.is_valid():
                        serializer.save(basket_master=basket_master)
                    else:
                        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
                
                return Response({'message': 'item saved successfully', "success": True}, status=status.HTTP_200_OK)
            else:
                return Response({'message': 'Basket ID does not exist for F&O', "success": False}, status=status.HTTP_400_BAD_REQUEST)

        except Exception as e:
                return Response({'message': str(e), "success": False}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

        
class BasketStockDetailViews(APIView):
    @method_decorator(csrf_exempt)
    def get(self, request, pk):
        try:
            basket_stock_detail = BasketStockDetail.objects.get(id=pk)
            serializer = BasketStockDetailSerializer(basket_stock_detail)
            return Response({'message': 'success', 
                             'success': True,
                             'data':serializer.data}, status=status.HTTP_200_OK)
        except Exception as e:
            return Response({'message': str(e), 'success': False}, 
                            status=status.HTTP_500_INTERNAL_SERVER_ERROR)
    
    @method_decorator(csrf_exempt)
    def put(self, request, pk):
        try:
            basket_stock_detail = BasketStockDetail.objects.get(id=pk)
            serializer = BasketStockDetailSerializer(basket_stock_detail, data=request.data)
            if serializer.is_valid():
                serializer.save()
                return Response({'message': 'update successfully', 
                                 'success': True,
                                 'data':serializer.data}, status=status.HTTP_200_OK)
            else:
                return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
        except Exception as e:
            return Response({'message': str(e), 
                             'success': False}, 
                            status=status.HTTP_500_INTERNAL_SERVER_ERROR)
    
    @method_decorator(csrf_exempt)
    def patch(self, request, pk):
        try:
            basket_stock_detail = BasketStockDetail.objects.get(id=pk)
            serializer = BasketStockDetailSerializer(basket_stock_detail, data=request.data, partial=True)
            if serializer.is_valid():
                serializer.save()
                return Response({'message': 'update successfully', 
                                 'data':serializer.data,
                                 'success': True}, status=status.HTTP_200_OK)
            else:
                return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
        except Exception as e:
            return Response({'message': str(e), 'success': False}, 
                            status=status.HTTP_500_INTERNAL_SERVER_ERROR)
    
    @method_decorator(csrf_exempt)
    def delete(self, request, pk):
        try:
            basket_stock_detail = BasketStockDetail.objects.get(id=pk)
            basket_stock_detail.delete()
            return Response({'message': 'Delete successfully',
                             'success': True},status=status.HTTP_200_OK)
        except Exception as e:
            return Response({'message': str(e), 'success': False}, 
                            status=status.HTTP_500_INTERNAL_SERVER_ERROR)

import random
import string
import time
def generate_random_string():
    words = ['SMC111', 0, 'ICIC679', '0']
    random_word = random.choice(words)
    return random_word

def generate_random_string_sof():
    words = ['SRKH111', 'ICIC111','MOSWAL111', 'SMC111']
    random_word = random.choice(words)
    return random_word


class updateBasket:
    @staticmethod
    def process_update(basket_master):
        try:
            running_instances_count = basket_master.client_instance.filter(is_squareof=False).count()
            running_instances_count_for_place_order = basket_master.client_instance.filter(is_excute=1).count()
            squareoffed_instances_count = basket_master.client_instance.filter(
                    Q(is_squareof=True) | Q(status='Failed')
                ).count()
            instances_count = basket_master.client_instance.all().count()

            # Check pending conditions

            if basket_master.spread_limit and basket_master.is_spread_limit_set and running_instances_count_for_place_order == 0:
                basket_master.status = 'pending'
            elif running_instances_count > 0 and running_instances_count_for_place_order > 0:
                basket_master.status = 'running'
            elif running_instances_count > 0:
                basket_master.status = 'running'
            elif squareoffed_instances_count > 0:
                basket_master.status = 'closed'
            elif instances_count == 0:
                basket_master.status = 'draft'
            else:
                basket_master.status = 'draft'

            basket_master.save()
        except Exception as e:
            print(e)

        


class BasketInstanceAPIViews(APIView):
    @method_decorator(csrf_exempt)
    def dispatch(self, *args, **kwargs):
        return super().dispatch(*args, **kwargs)
    
    @method_decorator(csrf_exempt)
    def get(self, request, *args, **kwargs):
        try:
            all_instances = BasketInstance.objects.all()
            serializer = BasketInstanceSerializer(all_instances, many=True)
            data = serializer.data

            for instance_data in data:
                instance_id = instance_data['id']
                instance_details = BasketInstanceDetails.objects.filter(BasketInstance_id=instance_id)
                detail_serializer = BasketInstanceDetailsSerializer1(instance_details, many=True)
                instance_data['details'] = detail_serializer.data

            return Response(data, status=status.HTTP_200_OK)
        except Exception as e:
            return JsonResponse({'message': str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

    
    @method_decorator(csrf_exempt)
    def post(self, request, *args, **kwargs):
        try:
            clients = request.data.get('clients', {})
            basket_id = request.data.get('basket_id')
            is_excute =  request.data.get('is_excute')
            if not basket_id:

                    return Response({'message': 'Basket ID required'}, status=status.HTTP_400_BAD_REQUEST)
            if is_excute == 1:
                basket_master = BasketMaster.objects.get(id = basket_id)
                print("basket_master",basket_master)
                basket_items = basket_master.basket_stock.all()
                print("basket_items",basket_items)
                if basket_master and basket_master.type == 'futureAndOptions':
                    print("basket_items_fno", basket_items)
                    obj = CustomCache.get(ttuser_session_key)
                    if not obj.all_accounts:
                        returning_resp = {'message': 'Session Expired','success': False}
                        return JsonResponse(returning_resp, status=400)
                    client_order_ids = []
                    for client in clients:
                        try:
                            client['basket_master'] = basket_id
                            client['is_excute'] = is_excute
                            client['status'] = client['status']
                            client['client_name'] = obj.all_accounts[client['client_id']].client_formal_name
                            serializer_instance = BasketInstanceSerializer(data=client)
                            if serializer_instance.is_valid():
                                basket_instance = serializer_instance.save(basket_master=basket_master)
                                print("basket_instance",basket_instance)
                                for item in basket_items:
                                    print("item",item)
                                    try:
                                        if item.item_order_side == 'BUY':
                                            orderId_value = self.process_order(basket_id, basket_instance, item, client, obj)
                                            if not orderId_value:
                                                break
                                            client_order_ids.append({'client_id': client['client_id'], 'order_id': orderId_value,
                                                                    'scripcode': item.item_scrip_code, 'orderSide':item.item_order_side})
                                    except Exception as ex:
                                        print("Error :",ex)
                                time.sleep(1)
                                for item in basket_items:
                                    try:
                                        if item.item_order_side == 'SELL':
                                            orderId_value = self.process_order(basket_id, basket_instance, item, client, obj)
                                            client_order_ids.append({'client_id': client['client_id'], 'order_id': orderId_value,
                                                                    'scripcode': item.item_scrip_code, 'orderSide':item.item_order_side})
                                    except Exception as ex:
                                        print("Error :",ex)
                                updateBasket.process_update(basket_master)

                            else:
                                return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
                        except Exception as ex:
                            print("Error :",ex)

                    return Response({'message': 'Order placed successfully',
                                     'client_order_ids': client_order_ids,
                                    "success": True
                                    }, status=status.HTTP_200_OK)
                else:
                    return Response({'message': 'Basket ID Not exixts for F&O',
                                    "success": False},
                                    status=status.HTTP_400_BAD_REQUEST)
            else:
                basket_master = BasketMaster.objects.get(id = basket_id)
                if basket_master.type == basket_master.spread_limit and basket_master.is_spread_limit_set:
                    basket_master.status="pending"
                basket_master.save()
                # print(basket_master.status)
                if basket_master and basket_master.type == 'futureAndOptions':
                    for client in clients:
                        client['basket_master'] = basket_id
                        client['is_excute'] = is_excute
                        serializer = BasketInstanceSerializer(data=client)
                        if serializer.is_valid():
                            serializer.save(basket_master=basket_master)
                        else:
                            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
                    
                    return Response({'message': 'client saved successfully',
                                    "success": True
                                    }, status=status.HTTP_200_OK)
        except Exception as e:
            return Response({'message': str(e), 
                             "success": False},
                            status=status.HTTP_500_INTERNAL_SERVER_ERROR)

    def process_order(self, basket_id, basket_instance, item, client, obj):

        instance_details_data = {
            'item_symbol' : item.item_symbol,
            'item_scrip_code' : item.item_scrip_code,
            'item_exchange' : item.item_exchange,
            'item_product_type' : item.item_product_type,
            'item_order_side' : item.item_order_side,
            'item_lot_size' : item.item_lot_size,
            'basket_master': basket_id,
            'BasketInstance': basket_instance.id,
            'item_lot_quantity': (item.item_lot_quantity) * (basket_instance.multiply_of),
            'ltp' : item.item_ltp,
            'buy_price' : item.item_ltp,
            'limit_price': 0.0,
            'sl_trigger_price':0.0,
            'order_status' : "Initiated"
        }        
        order_details = {
            "Symbol" : item.item_symbol,
            "Scripcode" : item.item_scrip_code,
            "Exchange" : item.item_exchange,
            "LotSize" :  item.item_lot_size,
            "OrderType" : item.item_order_type,
            "ProductType" : item.item_product_type,
            "OrderSide" : item.item_order_side,
            "Quantity" : item.item_lot_quantity * basket_instance.multiply_of,
            # "Quantity": instance_details_data['item_lot_quantity'],
            "LimitPrice" : item.limit_price,
            "SLTriggerPrice": 0.0,
            "OverNightSL": "OFF"
        }
        basket_master_object = BasketMaster.objects.get(id = basket_id)
        #print("basket_master_object",basket_master_object)
        if  basket_master_object.spread_limit and basket_master_object.is_spread_limit_set:
            # basket_master_object.status="pending"
            # basket_master_object.save()
            serializer_instance_details = BasketInstanceDetailsSerializer(data=instance_details_data)
            if serializer_instance_details.is_valid():
                serializer_instance_details.save()
                return {'message': 'Spread limit data saved successfully.', 'order_id': None}
        
        response = obj.place_order({client['client_id']: order_details})       
            
        clientID = response.get('clientID')
        appOrderID = response.get('appOrderID')
        message = response.get('message')
        status = response.get('status', False)       
              
        if not appOrderID:           
            return 0
        
        instance_details_data['order_id'] = appOrderID
        if not appOrderID:
            instance_details_data['order_status'] = 'Failed'
        else:
            try:
                order_details=obj.order_history_v2(client['client_id'], appOrderID)                
                instance_details_data['buy_price'] = order_details[0][0]['price']
                instance_details_data['order_status'] = order_details[0][0]['OrderStatus']

            except:
                instance_details_data['order_status'] = 'initiated'
        serializer_instance_details = BasketInstanceDetailsSerializer(data=instance_details_data)
        if serializer_instance_details.is_valid():
            serializer_instance_details.save()        
        return appOrderID 


class BasketSpreadLimitOrderAPI(APIView):
    @method_decorator(csrf_exempt)
    def dispatch(self, *args, **kwargs):
        return super().dispatch(*args, **kwargs)

    @method_decorator(csrf_exempt)
    def post(self, request, *args, **kwargs):
        try:
            # Fetch basket_id and is_execute from the request
            basket_id = request.data.get('basket_id')
            is_excute = int(request.data.get('is_excute', 0))

            # Validate basket_id and is_execute
            if not basket_id:
                return Response({'message': 'Basket ID is required.'}, status=status.HTTP_400_BAD_REQUEST)
            if is_excute != 1:
                return Response({'message': 'is_excute must be set to 1 to place orders.'}, status=status.HTTP_400_BAD_REQUEST)

            # Fetch the BasketMaster object
            basket_master = BasketMaster.objects.get(id=basket_id)
            if not basket_master:
                return Response({'message': 'Basket not found.'}, status=status.HTTP_404_NOT_FOUND)

            # Update basket status to "running"
            basket_master.status = "running"
            basket_master.save()

            # Fetch client details and related stock details from the database
            basket_instances = BasketInstance.objects.filter(basket_master=basket_master)
            basket_items = BasketStockDetail.objects.filter(basket_master=basket_master)

            if not basket_instances.exists() or not basket_items.exists():
                return Response({'message': 'No clients or stock details found for this basket.'},
                                status=status.HTTP_404_NOT_FOUND)

            # Retrieve session data
            obj = CustomCache.get(ttuser_session_key)
            if not obj or not obj.all_accounts:
                return Response({'message': 'Session expired or invalid.'}, status=status.HTTP_400_BAD_REQUEST)

            # Place orders for all clients
            client_order_results = []
            for basket_instance in basket_instances:
                for item in basket_items:
                    basket_instance.is_excute = 1
                    basket_instance.save()
                    order_result, instance_details_data = self.process_order(
                        basket_master.id, basket_instance, item, obj
                    )
                    if order_result:
                        client_order_results.append({
                            'client_id': basket_instance.client_id,
                            'order_result': order_result,
                            'item_details': instance_details_data
                        })
                    else:
                        client_order_results.append({
                            'client_id': basket_instance.client_id,
                            'item_details': instance_details_data
                        })
            # print(basket_master.status)
            return Response({
                'message': 'Orders placed successfully.',
                'client_order_results': client_order_results,
                'success': True
            }, status=status.HTTP_200_OK)

        except BasketMaster.DoesNotExist:
            return Response({'message': 'Basket not found.'}, status=status.HTTP_404_NOT_FOUND)
        except Exception as e:
            return Response({'message': str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

    def process_order(self, basket_id, basket_instance, item, obj):
        try:
            # Build order payload
            order_details = {
                "Symbol": item.item_symbol,
                "Scripcode": item.item_scrip_code,
                "Exchange": item.item_exchange,
                "LotSize": item.item_lot_size,
                "OrderType": "MARKET",
                "ProductType": item.item_product_type,
                "OrderSide": item.item_order_side,
                "Quantity": (item.item_lot_quantity) * (basket_instance.multiply_of),
                "LimitPrice": 0.0,
                "SLTriggerPrice": 0.0,
                "OverNightSL": "OFF"
            }

            # Initialize instance details
            instance_details_data = {

                'item_symbol' : item.item_symbol,
                'item_scrip_code' : item.item_scrip_code,
                'item_exchange' : item.item_exchange,
                'item_product_type' : item.item_product_type,
                'item_order_side' : item.item_order_side,
                'item_lot_size' : item.item_lot_size,
                'basket_master': basket_id,
                'BasketInstance': basket_instance.id,
                'item_lot_quantity': (item.item_lot_quantity) * (basket_instance.multiply_of),
                'ltp' : 0.0,
                'buy_price' : 0.0,
                'limit_price': 0.0,
                'sl_trigger_price':0.0,
                'order_status' : "Initiated"
            }

            # Place the order
            order_response = obj.place_order({basket_instance.client_id: order_details})
            if order_response:
                #order_id = order_response[0].get(basket_instance.client_id, None)
                order_id = order_response.get('appOrderID')
                if order_id:
                    instance_details_data['order_status'] = "Placed"
                    return {'order_id': order_id}, instance_details_data

            instance_details_data['order_status'] = "Failed"
            return None, instance_details_data

        except Exception as e:
            instance_details_data['order_status'] = f"Error: {e}"
            return None, instance_details_data

class BasketInstanceViews(APIView):
    @method_decorator(csrf_exempt)
    def get(self, request, pk):
        try:
            basket_instance = BasketInstance.objects.get(id=pk)
            serializer_instance = BasketInstanceSerializer(basket_instance)

            basket_instance_details = BasketInstanceDetails.objects.filter(BasketInstance=basket_instance)
            serializer_details = BasketInstanceDetailsSerializer(basket_instance_details, many=True)
            return Response({'message': 'success', 
                             'success': True,
                             'basket_instance': serializer_instance.data,
                             'basket_instance_details': serializer_details.data}, status=status.HTTP_200_OK)
        except Exception as e:
            return Response({'message': str(e), 'success': False}, 
                            status=status.HTTP_500_INTERNAL_SERVER_ERROR)
    
    @method_decorator(csrf_exempt)
    def put(self, request, pk):
        try:
            basket_stock_detail = BasketInstance.objects.get(id=pk)
            serializer = BasketInstanceSerializer(basket_stock_detail, data=request.data)
            if serializer.is_valid():
                serializer.save()
                return Response({'message': 'update successfully', 
                                 'success': True,
                                 'data':serializer.data}, status=status.HTTP_200_OK)
            else:
                return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
        except Exception as e:
            return Response({'message': str(e), 
                             'success': False}, 
                            status=status.HTTP_500_INTERNAL_SERVER_ERROR)
    
    @method_decorator(csrf_exempt)
    def patch(self, request, pk):
        try:
            basket_stock_detail = BasketInstance.objects.get(id=pk)
            serializer = BasketInstanceSerializer(basket_stock_detail, data=request.data, partial=True)
            if serializer.is_valid():
                serializer.save()
                return Response({'message': 'update successfully', 
                                 'data':serializer.data,
                                 'success': True}, status=status.HTTP_200_OK)
            else:
                return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
        except Exception as e:
            return Response({'message': str(e), 'success': False}, 
                            status=status.HTTP_500_INTERNAL_SERVER_ERROR)
    
    @method_decorator(csrf_exempt)
    def delete(self, request, pk):
        try:
            basket_stock_detail = BasketInstance.objects.get(id=pk)
            basket_stock_detail.delete()
            return Response({'message': 'Delete successfully',
                             'success': True},status=status.HTTP_204_NO_CONTENT)
        except Exception as e:
            return Response({'message': str(e), 'success': False}, 
                            status=status.HTTP_500_INTERNAL_SERVER_ERROR)
 

class BasketInstanceDetailsAPIViews(APIView):
    @method_decorator(csrf_exempt)
    def dispatch(self, *args, **kwargs):
        return super().dispatch(*args, **kwargs)
    
    @method_decorator(csrf_exempt)
    def post(self, request, *args, **kwargs):
        try:
            basket_id = request.data.get('basket_id')
            instance_details = request.data.get('instance_details', {})

            if not basket_id:
                return Response({'message': 'Basket ID required'}, status=status.HTTP_400_BAD_REQUEST)
            basket_master = BasketMaster.objects.get(id = basket_id)

            obj = CustomCache.get(ttuser_session_key)
            if obj is None:
                returning_resp = {'message': 'Session Expired', 'data': None, 'error': False, 'status': 'failed',
                                  'method': 'POST'}
                return JsonResponse(returning_resp, status=400)
            if basket_master and basket_master.type == 'futureAndOptions':
                for instance in instance_details:
                    print("instancefnodet:", instance)
                    BasketStockDetailObj = BasketStockDetail.objects.get(pk = instance['Basket_Stock_Detail'])
                    BasketInstanceObj = BasketInstance.objects.get(pk = instance['Basket_Instance'])
                    instance['BasketInstance'] = instance['Basket_Instance']
                    instance['BasketStockDetail'] = instance['Basket_Stock_Detail']
                    instance['basket_master'] = basket_id

                    #all details 
                    client_id = BasketInstanceObj.client_id
                    order_details = {
                        "Symbol" : BasketStockDetailObj.stock_symbol,
                        "Scripcode" : BasketStockDetailObj.stock_scrip_code,
                        "Exchange" : BasketStockDetailObj.stock_exchange,
                        "LotSize" :  1,
                        "OrderType" : "MARKET",
                        "ProductType" : BasketStockDetailObj.stock_product_type,
                        "OrderSide" : BasketStockDetailObj.stock_order_side,
                        "Quantity" : instance['quantity'],
                        "LimitPrice" : instance['limit_price'],
                        "SLTriggerPrice": instance['sl_trigger_price'],
                        "OverNightSL": "OFF"

                    }
                    response = obj.place_order({client_id: order_details})
                    if response is None or not response:
                        orderId_value = 0
                    else:                       
                        orderId_value = response.get('appOrderID');
                    instance['order_id'] = orderId_value
                    serializer = BasketInstanceDetailsSerializer(data=instance)
                    if serializer.is_valid():
                        serializer.save(basket_master=basket_master)
                    else:
                        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
                
                return Response({'message': 'basket instance details saved successfully',
                                 "success": True
                                 }, status=status.HTTP_200_OK)
            else:
                return Response({'message': 'Basket ID Not exixts for F&O',
                                 "success": False},
                                status=status.HTTP_400_BAD_REQUEST)
        except Exception as e:
            return Response({'message': str(e), 
                             "success": False},
                            status=status.HTTP_500_INTERNAL_SERVER_ERROR)

class OrderProcessor:
    @staticmethod
    def process_order(obj, basket_instance, detail, order_side):
        order_details = {
            "Symbol": detail.item_symbol,
            "Scripcode": detail.item_scrip_code,
            "Exchange": detail.item_exchange,
            "LotSize": detail.item_lot_size,
            "OrderType": "MARKET",
            "ProductType": detail.item_product_type,
            "OrderSide": order_side,
            "Quantity": detail.item_lot_quantity,
            "LimitPrice": 0.0,
            "SLTriggerPrice": 0.0,
            "OverNightSL": "OFF"
        }
        response = obj.place_order({basket_instance.client_id: order_details})
        orderId_value = response.get('appOrderID') if response else None

        if not orderId_value:
            detail.squareof_status = 'Failed'
        else:
            try:
                order_data = obj.order_history_v2(basket_instance.client_id, orderId_value)
                order_info = order_data[0][0]
                price = order_info.get('price')
                detail.squareof_price = float(price) if price else 0.0
                detail.squareof_status = order_info.get('OrderStatus', 'Unknown')
                detail.squareof_order_id = orderId_value
                detail.is_squareof = True
            except Exception as e:
                detail.squareof_status = 'Squareof in process'
                detail.squareof_order_id = orderId_value
                detail.is_squareof = True

        detail.save(update_fields=['squareof_price', 'squareof_status', 'squareof_order_id', 'is_squareof'])
        return orderId_value
    def process_squreoff(obj, basket_instance, order_ids: list):
        if not order_ids:
            print("There is no order id in list")
            return

        for order in order_ids:
            if order['order_id'] == 0:
                continue

            squreoff_obj = BasketInstanceDetails.objects.filter(
                order_id=order['order_id'],
                BasketInstance=basket_instance
            ).first()

            if not squreoff_obj:
                print(f"No BasketInstanceDetails found for order_id {order['order_id']}")
                continue

            print(f"Processing square-off for {squreoff_obj.item_symbol} - Original Side: {squreoff_obj.item_order_side}")

            if squreoff_obj.item_order_side == 'BUY':
                new_order_id = OrderProcessor.process_order(obj, basket_instance, squreoff_obj, order_side='SELL')
            else:
                new_order_id = OrderProcessor.process_order(obj, basket_instance, squreoff_obj, order_side='BUY')

            print(f"Square-off Order Placed: {new_order_id}")


class BasketInstanceSquareofAPI(APIView):
    @method_decorator(csrf_exempt)
    def dispatch(self, *args, **kwargs):
        return super().dispatch(*args, **kwargs)
    
    @method_decorator(csrf_exempt)
    def post(self, request, pk):
        try:
            basket_instance = BasketInstance.objects.get(id=pk)
            basket_master = basket_instance.basket_master
            basket_instance_details = BasketInstanceDetails.objects.filter(BasketInstance=basket_instance)
            obj = CustomCache.get(ttuser_session_key)
            print(obj.all_accounts)
            if not obj.all_accounts:
                returning_resp = {'message': 'Session Expired','success': False}
                return JsonResponse(returning_resp, status=400)
            else:
                client_order_ids = []
                if basket_instance.is_squareof == False:
                    for detail in basket_instance_details:
                        if detail.item_order_side == 'SELL' and  detail.is_squareof == False:
                            orderId_value = OrderProcessor.process_order(obj, basket_instance, detail, order_side = 'BUY')
                            client_order_ids.append({'client_id': basket_instance.client_id, 'order_id': orderId_value,
                                                                    'scripcode': detail.item_scrip_code, 'orderSide':'BUY'})

                        elif detail.item_order_side == 'BUY' and  detail.is_squareof == False:
                            orderId_value = OrderProcessor.process_order(obj, basket_instance, detail, order_side = 'SELL')
                            client_order_ids.append({'client_id': basket_instance.client_id, 'order_id': orderId_value,
                                                                    'scripcode': detail.item_scrip_code, 'orderSide':'SELL'})

                else:
                    return Response({
                    'message': 'Already squareof',
                    'success': True,
                }, status=status.HTTP_200_OK)

                basket_instance.is_squareof = True
                basket_instance.status = "closed"
                basket_instance.updated_at = datetime.datetime.now()
                basket_instance.save()
                serializer_instance = BasketInstanceSerializer(basket_instance)

                updateBasket.process_update(basket_master)
                
                return Response({
                    'message': 'Squareof successfully',
                    'basket_instance': serializer_instance.data,
                    'client_order_ids': client_order_ids,
                    'success': True,
                }, status=status.HTTP_200_OK)
        except BasketInstance.DoesNotExist:
            return Response({'message': 'BasketInstance does not exist.', 'success': False}, status=status.HTTP_404_NOT_FOUND)
        except Exception as e:
            return Response({'message': str(e), 'success': False}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

    

class BasketAllInstanceSquareofAPI(APIView):
    @method_decorator(csrf_exempt)
    def dispatch(self, *args, **kwargs):
        return super().dispatch(*args, **kwargs)
    
    @method_decorator(csrf_exempt)
    def post(self, request):
        try:
            obj = CustomCache.get(ttuser_session_key)
            if not obj.all_accounts:
                returning_resp = {'message': 'Session Expired','success': False}
                return JsonResponse(returning_resp, status=400)
            instance_ids = request.data.get('instance_ids', [])
            error_responses = []
            success_responses = []
            for instance in instance_ids:
                try:
                    basket_instance = BasketInstance.objects.get(id=instance)
                    basket_instance_details = BasketInstanceDetails.objects.filter(BasketInstance=basket_instance)
                    obj = CustomCache.get(ttuser_session_key)
                    if not obj.all_accounts:
                        returning_resp = {'message': 'Session Expired','success': False}
                        return JsonResponse(returning_resp, status=400)
                    else:
                        if basket_instance.is_squareof == False:
                            for detail in basket_instance_details:
                                if detail.item_order_side == 'SELL' and  detail.is_squareof == False:
                                    orderId_value = OrderProcessor.process_order(obj, basket_instance, detail, order_side = 'BUY')
                                    success_responses.append({'basket_instance': basket_instance.id, 'client_id': basket_instance.client_id, 'order_id': orderId_value,
                                                                            'scripcode': detail.item_scrip_code, 'orderSide':'BUY'})

                                elif detail.item_order_side == 'BUY' and  detail.is_squareof == False:
                                    orderId_value = OrderProcessor.process_order(obj, basket_instance, detail, order_side = 'SELL')
                                    success_responses.append({'basket_instance': basket_instance.id, 'client_id': basket_instance.client_id, 'order_id': orderId_value,
                                                                            'scripcode': detail.item_scrip_code, 'orderSide':'SELL'})
                        else:
                            error_responses.append({'basket_instance': basket_instance.id ,'message': 'Already squareof','success': True,})

                        basket_instance.is_squareof = True
                        basket_instance.status = "closed"
                        basket_instance.save()

                except Exception as e:
                    error_responses.append({instance:str(e)})
            
            return Response({
                'message': 'Squareof successfully',
                'success': True,
                'error_responses': error_responses,
                'success_responses': success_responses
            }, status=status.HTTP_200_OK)
        except BasketMaster.DoesNotExist:
            return Response({'message': 'BasketMaster does not exist.', 'success': False}, status=status.HTTP_404_NOT_FOUND)
        except Exception as e:
            return Response({'message': str(e), 'success': False}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

