from .__mappings import ProductType
from enum import Enum


class Exchange(Enum):
    NSE = "N"
    BSE = "B"
    MCX = "M"


class ExchangeSegment(Enum):
    CASH = "C"
    DERIVATIVE = "D"
    CURRENCY = "U"


class OrderFor(Enum):
    PLACE = "P"
    MODIFY = "M"
    CANCEL = "C"


class OrderType(Enum):
    BUY = "BUY"
    SELL = "SELL"


class OrderValidity(Enum):
    DAY = 0
    GTD = 1
    GTC = 2
    IOC = 3
    EOS = 4
    FOK = 6


class AHPlaced(Enum):
    AFTER_MARKET_CLOSED = "Y"
    NORMAL_ORDER = "N"


class ToFPAISA:
    @staticmethod
    def product_type(value):
        value = value.upper()
        if value == "MIS":
            return True
        elif value == "SELLFROMDP":
            return False
        elif value == "BTST":
            return False
        elif value == "NRML":
            return False
        else:
            return None

    @staticmethod
    def order_type(value):
        value = value.upper()
        if value == "LIMIT":
            return "LIMIT"
        elif value == "MARKET":
            return "MARKET"
        elif value == "STOPLIMIT":
            return "STOPLOSS"
        elif value == "STOPMARKET":
            return "STOPLOSS"
        else:
            return None

    @staticmethod
    def exchange(value):
        value = value.upper()
        if "NSE" in value:
            return Exchange.NSE.value
        elif "BSE" in value:
            return Exchange.BSE.value
        elif "MCX" in value:
            return Exchange.MCX.value
        else:
            return value

    @staticmethod
    def exchange_segment(value):
        if value.lower() in ["cash", "c"]:
            return 'C'
        elif  value.lower() in ["derivative", "d"]:
            return 'D'
        elif value.lower() in ["currency", "u"]:
            return 'U'
        else:
            return value
