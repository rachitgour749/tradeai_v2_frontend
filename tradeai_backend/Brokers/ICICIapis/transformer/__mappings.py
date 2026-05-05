######################################################################################################################
######################################################################################################################
#                                                MARGIN  MAPPING                                                     #
######################################################################################################################
######################################################################################################################
import enum
import sys
from loguru import logger

logger.remove()
logger.add(sys.stdout, level="INFO",

           format="<green>{time: HH:mm:ss}</green> | <bold>{message}</bold>")

def log_response(message: str) -> None:
    logger.info(message)

class ProductType(enum.Enum):
    NORMAL = "cash"
    NRML = "NRML"
    INTRADAY = "INTRADAY"
    DELIVERY = "DELIVERY"
    BTST = "BTST"
    SELLFROMDP = "SELLFROMDP"

    def __str__(self):
        return self.value

class MappingOrderBook:
    def __init__(self, mos):
        self.__redundant_data = {}
        self.__MappingOrderbook = {
            "LoginID": "ClientID",
            "ClientID": "ClientID",
            "AppOrderID": "order_id",
            "OrderReferenceID": "order_id",
            "OrderCategoryType": "order_type",
            "ExchangeSegment": "exchange_code",
            "ExchangeInstrumentID": "stock_code",
            "OrderSide": "action",
            "OrderType": "order_type",
            "ProductType": "producttype",
            "TimeInForce": "duration",
            "OrderPrice": "price",
            "OrderQuantity": "quantity",
            "OrderStopPrice": "stoploss",
            "OrderStatus": "status",
            "OrderAverageTradedPrice": "average_price",
            "LeavesQuantity": "quantity",
            "CumulativeQuantity": "quantity",
            "OrderDisclosedQuantity": "disclosedquantity",
            "OrderGeneratedDateTime": "order_datetime",
            "ExchangeTransactTime": "order_datetime",
            "TradingSymbol": "stock_code",
            "LastUpdateDateTime": "order_datetime",
            "OrderExpiryDate": "expirydate",
            "CancelRejectReason": "user_remark",
            "OrderUniqueIdentifier": "order_id",
            "OrderLegStatus": "status",
            "BoLegDetails": "status",
            "IsSpread": None,
            "BoEntryOrderId": "order_id",
            "ExchangeOrderID": "order_id",
            "MessageCode": 200,
            "MessageVersion":None,
            "TokenID": "orderid",
            "ApplicationType": None,
            "SequenceNumber": None,
            "IsAMO": None,
            "Broker": "Broker",
            "ClientName": "ClientName",
            "LotSize": "lotsize"
        }
        self.mos = mos

    def __call__(self, *args, **kwargs):
        if "status" in self.mos and self.mos["status"] == "Ordered":
            self.mos["status"] = "Pending"
        return {mapKey: self.mos[mapVal] for mapKey, mapVal in self.__MappingOrderbook.items() if
                mapVal in self.mos.keys()} | self.__redundant_data

class MappingMargin:

    def __init__(self, mos):
        self.mos = mos

        self.__MappingMargin = {
            "cashAvailable": "Bal",
            "collateral": "collateral",
            "marginUtilized": "0",
            "netMarginAvailable": "netMarginAvailable",
            "Broker": "Broker",
            "ClientName" : "ClientName"
        }

    def __call__(self, *args, **kwargs):
        if 'Error' in self.mos:
            return {"Error": self.mos.get('Error', 'Unknown Error')}
        
        cash_available = float(self.mos.get('Bal', 0))
        margin_utilized = float(self.mos.get('netMarginAvailable', 0))
        
        net_margin_available = cash_available - margin_utilized
        
        result = {mapKey: self.mos.get(mapVal, "0") for mapKey, mapVal in self.__MappingMargin.items() if mapVal in self.mos.keys()}
        
        result["marginUtilized"] = str(net_margin_available)
        result.update({
            "MTM": "0",
            "UnrealizedMTM": "0",
            "RealizedMTM": "0",
        })
        
        return result