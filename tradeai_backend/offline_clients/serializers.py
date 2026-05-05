from rest_framework.serializers import ModelSerializer
from .models import OfflineClient, OfflineHolding, SMTPCredentials, EmailTemplate
from rest_framework.exceptions import ValidationError
from sqlalchemy import create_engine, text
from TTTFEPS.settings import BASE_DIR
from rest_framework import serializers

class OfflineClientSerializers(ModelSerializer):
    class Meta:
        model = OfflineClient
        fields = ['id','clientCode', 'clientName', 'brokerName', 'user', 'email']


class OfflineHoldingSerializers(ModelSerializer):
    class Meta:
        model = OfflineHolding
        # exclude = ['scripcode']
        fields = '__all__'

    def validate_broker_name(self, value):
        allowed_brokers = ['IIFL', 'SMC', 'MOSWAL', 'FPAISA', 'ANGELONE', 'SHAREKHAN', 'ICICI', 'UPSTOX', 'ZERODHA', 'GROWW']
        if value.upper() not in allowed_brokers:
            raise ValidationError("A valid broker is required.")
        return value.upper()
    
    def create(self, validated_data):
        validated_data['broker_name'] = validated_data['broker_name'].upper()
        exchange = validated_data.get('exchange', 'BSE')
        scripcode = self.ScripcodeBySymbol(validated_data['symbol'], exchange)
        if scripcode is None:
            raise ValidationError({"scripcode": ["Scripcode not found for the given symbol name and exchange"]})
        validated_data['scripcode'] = scripcode
        return super().create(validated_data)
    
    def update(self, instance, validated_data):
        validated_data['broker_name'] = validated_data['broker_name'].upper()
        exchange = validated_data.get('exchange', 'BSE')
        scripcode = self.ScripcodeBySymbol(validated_data['symbol'], exchange)
        if scripcode is None:
            raise ValidationError({"scripcode": ["Scripcode not found for the given symbol name and exchange"]})
        validated_data['scripcode'] = scripcode
        return super().update(instance, validated_data)
    

    @staticmethod
    def ScripcodeBySymbol(strategy_name: str, exchange: str) -> int:
        """
        Returns the corresponding scripcode for the given input strategy_name.
            'TATAPOWER' -> 500400
        """

        exchange = exchange.upper()
        if exchange == 'BSE':
            exchange = 'B'
        elif exchange == 'NSE':
            exchange = 'N'
        else:
            raise ValueError(f"Unsupported exchange: {exchange}")
        
        exchange = exchange[0].upper()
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
    

class SMTPCredentialsSerializer(serializers.ModelSerializer):
    class Meta:
        model = SMTPCredentials
        fields = '__all__'


class EmailTemplateSerializer(serializers.ModelSerializer):
    class Meta:
        model = EmailTemplate
        fields = ['subject', 'content']