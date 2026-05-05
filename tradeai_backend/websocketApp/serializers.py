from rest_framework import serializers
from .models import WebhookDetails, ClientDetails, WebhookOrderDetails

class ClientDetailsSerializer(serializers.ModelSerializer):
    class Meta:
        model = ClientDetails
        fields = '__all__'

class WebhookDetailsSerializer(serializers.ModelSerializer):
    client_details = ClientDetailsSerializer(many=True, read_only=True)

    class Meta:
        model = WebhookDetails
        fields = '__all__'

class WebhookOrderDetailsSerializer(serializers.ModelSerializer):
    created_at = serializers.SerializerMethodField()

    class Meta:
        model = WebhookOrderDetails
        fields = ['trading_json', 'created_at']
    
    def get_created_at(self, obj):
        return obj.created_at.strftime("%Y-%m-%d %H:%M:%S")
