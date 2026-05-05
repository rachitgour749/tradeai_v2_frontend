from .__mappings import ProductType


class ToSHAREKHAN:
    @staticmethod
    def product_type(value):
        value = value.upper()
        if value == "MIS":
            return "BIGTRADE"
        elif value == "BTST":
            return "BTST"
        elif value == "NRML":
            return "INVESTMENT"
        else:
            return None

    @staticmethod
    def order_type(value):
        value = value.upper()
        if value == "LIMIT":
            return "LIMIT"
        elif value == "MARKET":
            return "Normal"
        elif value == "STOPLIMIT":
            return "STOPLOSS"
        elif value == "STOPMARKET":
            return "STOPLOSS"
        else:
            return None
    
    @staticmethod
    def transaction_Type(value): #Buy and sell , OrderSide
        value = value.upper()
        if value == "BUY":
            return "B"
        elif value == "SELL":
            return "S"
        elif value == "STOPMARKET":
            return "SM"
        else:
            return None