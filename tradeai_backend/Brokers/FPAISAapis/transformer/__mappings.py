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
            "LoginID": "OrderRequesterCode",
            "ClientID": "OrderRequesterCode",
            "AppOrderID": "BrokerOrderId",
            "OrderReferenceID": "RemoteOrderID",
            "OrderCategoryType": "RequestType",
            "ExchangeSegment": "ExchType",
            "ExchangeInstrumentID": "ScripCode",
            "OrderSide": "BuySell",
            "OrderType": "DelvIntra",
            "ProductType": "DelvIntra",
            "TimeInForce": "OrderValidity",
            "OrderPrice": "Rate",
            "OrderQuantity": "Qty",
            "OrderStopPrice": "SLTriggerRate",
            "OrderStatus": "OrderStatus",
            "OrderAverageTradedPrice": "AveragePrice",
            "LeavesQuantity": "PendingQty",
            "CumulativeQuantity": "TradedQty",
            "OrderDisclosedQuantity": "DisClosedQty",
            "OrderGeneratedDateTime": "BrokerOrderTime",
            "ExchangeTransactTime": "ExchOrderTime",
            "TradingSymbol": "ScripName",
            "LastUpdateDateTime": "ExchOrderTime",
            "OrderExpiryDate": "OrderValidUpto",
            "CancelRejectReason": "Reason",
            "OrderUniqueIdentifier": "RemoteOrderID",
            "OrderLegStatus": "OrderStatus",
            "BoLegDetails": "RemoteOrderID",
            "IsSpread": "IsSpread",
            "BoEntryOrderId": "RemoteOrderID",
            "ExchangeOrderID": "ExchOrderID",
            "MessageCode": "RemoteOrderID",
            "MessageVersion": "IsSpread",
            "TokenID": "RemoteOrderID",
            "ApplicationType": "IsSpread",
            "SequenceNumber": "IsSpread",
            "IsAMO": "IsSpread",
            "Broker": "Broker",
            "ClientName": "ClientName",
            "LotSize": "lotsize"
        }

        self.mos = mos

    def __call__(self, *args, **kwargs):
        return {mapKey: self.mos[mapVal] for mapKey, mapVal in self.__MappingOrderbook.items() if
                mapVal in self.mos.keys()} | self.__redundant_data


######################################################################################################################
######################################################################################################################
#                                                MARGIN  MAPPING                                                     #
######################################################################################################################
######################################################################################################################

class MappingMargin:

    def __init__(self, mos):
        self.__redundant_data = {
            "collateral": 0,
            "marginUtilized": "0",
            "MTM": "0",
            "UnrealizedMTM": "0",
            "RealizedMTM": "0",
        }
        self.__MappingMargin = {

            "cashAvailable": "Bal",
            "collateral": 0,
            "marginUtilized": "0",
            "netMarginAvailable": "Bal",
            "MTM": "0",
            "UnrealizedMTM": "0",
            "RealizedMTM": "0",
            "Broker": "Broker"

        }

        self.mos = mos

    def __call__(self, *args, **kwargs):
        return {mapKey: self.mos[mapVal] for mapKey, mapVal in self.__MappingMargin.items() if
                mapVal in self.mos.keys()} | self.__redundant_data








#######################################################################################################################
