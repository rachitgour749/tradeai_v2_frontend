import json
from rest_framework import serializers as rest_framework_serializers
from django.core import serializers
from .models import *


class basket_serializer:
    @staticmethod
    def s(user):
        serialized_data = json.loads(serializers.serialize('json', [user]))
        serialized_data = serialized_data[0]['fields']

        print("Serialized data: ", serialized_data)
        return serialized_data


class BasketOrderSerializer(rest_framework_serializers.ModelSerializer):
    class Meta:
        model = BasketOrder
        fields = '__all__'

class BasketStockDetailSerializer(rest_framework_serializers.ModelSerializer):
    class Meta:
        model = BasketStockDetail
        fields = '__all__'

class BasketMasterSerializer(rest_framework_serializers.ModelSerializer):
    basket_orders = BasketOrderSerializer(many=True, read_only=True)
    
    class Meta:
        model = BasketMaster
        fields = '__all__' 


class BasketInstanceSerializer(rest_framework_serializers.ModelSerializer):
    class Meta:
        model = BasketInstance
        fields = '__all__' 

class BasketInstanceDetailsSerializer(rest_framework_serializers.ModelSerializer):
    class Meta:
        model = BasketInstanceDetails
        fields = '__all__'

class BasketInstanceDetailsSerializer1(rest_framework_serializers.ModelSerializer):
    class Meta:
        model = BasketInstanceDetails
        fields = fields = ['is_squareof', 'squareof_price', 'buy_price', 'item_lot_quantity', 'item_lot_size', 'item_exchange', 'item_scrip_code','order_status']

class BasketMasterSerializerWithFutureAndOptions(rest_framework_serializers.ModelSerializer):
    client_instance = BasketInstanceSerializer(many=True, read_only=True)
    basket_stock = BasketStockDetailSerializer(many=True, read_only=True)
    
    class Meta:
        model = BasketMaster
        fields = '__all__' 