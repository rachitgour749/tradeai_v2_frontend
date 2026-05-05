######################################################################################################################
######################################################################################################################
#                                             ORDER BOOK MAPPING                                                     #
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
    NORMAl = "NORMAL"
    VALUEPLUS = "VALUEPLUS"
    DELIVERY = "DELIVERY"
    BTST = "BTST"
    SELLFROMDP = "SELLFROMDP"

    def __str__(self):
        return self.value

class MappingOrderBook:
    def __init__(self, mos):
        self.__redundant_data = {}
        self.__MappingOrderbook = {
            "LoginID": "client_id",
            "ClientID": "client_id",
            "AppOrderID": "orderid",
            "OrderReferenceID": "uniqueorderid",
            "OrderCategoryType": "ordertype",
            "ExchangeSegment": "exchange",
            "ExchangeInstrumentID": "symboltoken",
            "OrderSide": "transactiontype",
            "OrderType": "ordertype",
            "ProductType": "producttype",
            "TimeInForce": "duration",
            "OrderPrice": "price",
            "OrderQuantity": "quantity",
            "OrderStopPrice": "stoploss",
            "OrderStatus": "orderstatus",
            "OrderAverageTradedPrice": "averageprice",
            "LeavesQuantity": "quantity",
            "CumulativeQuantity": "quantity",
            "OrderDisclosedQuantity": "disclosedquantity",
            "OrderGeneratedDateTime": "updatetime",
            "ExchangeTransactTime": "exchorderupdatetime",
            "TradingSymbol": "tradingsymbol",
            "LastUpdateDateTime": "updatetime",
            "OrderExpiryDate": "expirydate",
            "CancelRejectReason": "text",
            "OrderUniqueIdentifier": "",
            "OrderLegStatus": "orderstatus",
            "BoLegDetails": "orderid",
            "IsSpread": "IsSpread",
            "BoEntryOrderId": "orderid",
            "ExchangeOrderID": "uniqueorderid",
            "MessageCode": "orderid",
            "MessageVersion": "IsSpread",
            "TokenID": "orderid",
            "ApplicationType": "IsSpread",
            "SequenceNumber": "IsSpread",
            "IsAMO": "IsSpread",
            "Broker": "Broker",
            "ClientName": "ClientName",
            "LotSize": "lotsize"
        }
        self.mos = mos

    def __call__(self, *args, **kwargs):
        mapped_data = {mapKey: self.mos[mapVal] for mapKey, mapVal in self.__MappingOrderbook.items() if mapVal in self.mos.keys()}
        
        if "OrderQuantity" in mapped_data:
            try:
                mapped_data["OrderQuantity"] = int(mapped_data["OrderQuantity"])
            except ValueError:
                pass
        if "OrderStatus" in mapped_data:
            try:
                if mapped_data["OrderStatus"] == "rejected":
                    mapped_data["OrderQuantity"] = "Rejected"
                elif mapped_data["OrderStatus"] == "complete":
                    mapped_data["OrderQuantity"] = "Executed"
            except Exception as e:
                pass
        
        return mapped_data | self.__redundant_data


######################################################################################################################
######################################################################################################################
#                                                MARGIN  MAPPING                                                     #
######################################################################################################################
######################################################################################################################

class MappingMargin:

    def __init__(self, mos):
        self.__redundant_data = {
            "collateral": "0",
            "MTM": "0",
            "UnrealizedMTM": "0",
            "RealizedMTM": "0",
        }
        self.__MappingMargin = {

            "cashAvailable": "Bal",
            "collateral": "0",
            "marginUtilized": "margin_utilized",
            "netMarginAvailable": "net",
            "MTM": "0",
            "UnrealizedMTM": "0",
            "RealizedMTM": "0",
            "Broker": "Broker",
            "ClientName":"ClientName"
        }
        self.mos = mos

    def __call__(self, *args, **kwargs):
        return {mapKey: self.mos[mapVal] for mapKey, mapVal in self.__MappingMargin.items() if
                mapVal in self.mos.keys()} | self.__redundant_data