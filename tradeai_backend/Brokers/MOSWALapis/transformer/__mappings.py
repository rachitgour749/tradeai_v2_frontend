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
    NORMAL = "NORMAL"
    NRML = "NRML"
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
            "LoginID": "clientid", "ClientID": "clientid",
            "AppOrderID": "uniqueorderid", "OrderReferenceID": "algoid",
            "OrderCategoryType": "ordercategory", "ExchangeSegment": "exchange",
            "ExchangeInstrumentID": "symboltoken", "OrderSide": "buyorsell",
            "OrderType": "ordertype", "ProductType": "producttype",
            "TimeInForce": "orderduration", "OrderPrice": "price",
            "OrderQuantity": "orderqty", "OrderStopPrice": "triggerprice",
            "OrderStatus": "orderstatus", "OrderAverageTradedPrice": "averageprice",
            "LeavesQuantity": "totalqtyremaining", "CumulativeQuantity": "totalqtytraded",
            "OrderDisclosedQuantity": "disclosedqty", "OrderGeneratedDateTime": "entrydatetime",
            "ExchangeTransactTime": "recordinserttime", "TradingSymbol": "symbol",
            "LastUpdateDateTime": "lastmodifiedtime", "OrderExpiryDate": "goodtilldate",
            "CancelRejectReason": "error", "OrderUniqueIdentifier": "tag",
            "OrderLegStatus": "orderstatus", "BoLegDetails": "algoid",
            "IsSpread": "algocategory", "BoEntryOrderId": "", "ExchangeOrderID": "orderid",
            "MessageCode": "algoid", "MessageVersion": "algocategory",
            "TokenID": "algoid", "ApplicationType": "algocategory",
            "SequenceNumber": "algocategory", "IsAMO": "algocategory",
            "Broker": "Broker","ClientName": "ClientName",
            "LotSize": "lotsize"}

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
            "collateral": mos['collateral'],
            "marginUtilized": mos['marginUtilized'],
            "MTM": "0",
            "UnrealizedMTM": mos['unrealizedMTM'],
            "RealizedMTM": mos['realizedMTM'],
        }
        self.__MappingMargin = {

            "cashAvailable": "cashAvailable",
            "collateral": "collateral",
            "marginUtilized": "marginUtilized",
            "netMarginAvailable": "netMarginAvailable",
            "MTM": "0",
            "UnrealizedMTM": "unrealizedMTM",
            "RealizedMTM": "realizedMTM",
            "Broker": "Broker",
            "ClientName" : "ClientName"
        }

        self.mos = mos

    def __call__(self, *args, **kwargs):
        return {mapKey: self.mos[mapVal] for mapKey, mapVal in self.__MappingMargin.items() if
                mapVal in self.mos.keys()} | self.__redundant_data








#######################################################################################################################

#
# x = {
#     "clientid": "SRKH1298",
#     "exchange": "NSE",
#     "symboltoken": 14894,
#     "producttype": "DELIVERY",
#     "symbol": "CENTRALBK EQ",
#     "instrumenttype": "",
#     "series": "EQ",
#     "strikeprice": 0,
#     "optiontype": "EQ",
#     "expirydate": "0",
#     "lotsize": 1,
#     "precision": 2,
#     "multiplier": 1,
#     "tradeprice": 43.4,
#     "tradeqty": 1,
#     "tradevalue": 43.4,
#     "buyorsell": "BUY",
#     "orderid": "1000000034300881",
#     "tradeno": "4331089",
#     "tradetime": "23-Oct-2023 13:57:27",
#     "uniqueorderid": "2300002SRKH1298",
#     "Broker": "MOSWAL",
#     "ClientName": None
# }
# {
#     "LoginID": x['clientid'],
#     "ClientID": x['clientid'],
#     "AppOrderID": x['uniqueorderid'],
#     "OrderReferenceID": "",
#     "GeneratedBy": "MSWAPI",
#     "ExchangeOrderID": x['orderid'],
#     "OrderCategoryType": x['producttype'],
#     "ExchangeSegment": x['exchange'],
#     "ExchangeInstrumentID": x['symboltoken'],
#     "OrderSide": x['buyorsell'],
#     "OrderType": x['ordertype'],
#     "ProductType": x['producttype'],
#     "TimeInForce": x['orderduration'],
#     "OrderPrice": x['tradeprice'],
#     "OrderQuantity": x['orderqty'],
#     "OrderStopPrice": x['triggerprice'],
#     "OrderStatus":x['orderstatus'],
#     "OrderAverageTradedPrice": 'NA',
#     "LeavesQuantity": 'NA',
#     "CumulativeQuantity": x['tradeqty'],
#     "OrderDisclosedQuantity": 0,
#     "OrderGeneratedDateTime": 'NA',
#     "ExchangeTransactTime": x['tradetime'],
#     "LastUpdateDateTime": x['tradetime'],
#     "OrderUniqueIdentifier": 'NA',
#     "OrderLegStatus": "SingleOrderLeg",
#     "LastTradedPrice": x['tradeprice'],
#     "LastTradedQuantity": x['tradeqty'],
#     "LastExecutionTransactTime": x['tradetime'],
#     "ExecutionID": x['tradeno'],
#     "ExecutionReportIndex": 'NA',
#     "IsSpread": False,
#     "MessageCode": 'NA',
#     "MessageVersion": 'NA',
#     "TokenID": 'NA',
#     "ApplicationType": 'NA',
#     "SequenceNumber": 'NA'
# }