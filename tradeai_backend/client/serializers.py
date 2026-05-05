from rest_framework import serializers
from .models import clientsDetails, WatchlistMaster, WatchlistDetails

class ClientDetailsSerializer(serializers.ModelSerializer):
    class Meta:
        model = clientsDetails
        fields = ['client_id', 'client_name', 'broker', 'apiKey', 'secretKey', 'password', 'dob', 'totp', 'appName', 'appSource', 'pin', 'email', 'encKey', 'userId']


class WatchlistMasterSerializer(serializers.ModelSerializer):
    details = serializers.PrimaryKeyRelatedField(many=True, read_only=True)

    class Meta:
        model = WatchlistMaster
        fields = '__all__'


class WatchlistDetailsSerializer(serializers.ModelSerializer):
    class Meta:
        model = WatchlistDetails
        fields = '__all__'



class ClientsDetailsSerializer(serializers.ModelSerializer):
    class Meta:
        model = clientsDetails
        fields = '__all__' 
