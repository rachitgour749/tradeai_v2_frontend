######################################################################################################################
######################################################################################################################
#                                             ORDER BOOK MAPPING                                                     #
######################################################################################################################
######################################################################################################################
import enum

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
            "LoginID": "customerId",
            "ClientID": "customerId",
            "AppOrderID": "orderId",
            "OrderReferenceID": "orderId",
            "OrderCategoryType": "productType",
            "ExchangeSegment": "exchange",
            "ExchangeInstrumentID": "exchOrderId",
            "OrderSide": "buySell",
            "OrderType": "orderType",
            "ProductType": "productType",
            "TimeInForce": "afterHour",
            "OrderPrice": "orderPrice",
            "OrderQuantity": "orderQty",
            "OrderStopPrice": "triggerPrice",
            "OrderStatus": "orderStatus",
            "OrderAverageTradedPrice": "orderPrice",
            "LeavesQuantity": "orderQty",
            "CumulativeQuantity": "orderQty",
            "OrderDisclosedQuantity": "orderQty",
            "OrderGeneratedDateTime": "orderDateTime",
            "ExchangeTransactTime": "exchDateTime",
            "TradingSymbol": "tradingSymbol",
            "LastUpdateDateTime": "lastModTime",
            "OrderExpiryDate": "goodtilldate",
            "CancelRejectReason": "errorMsg",
            "OrderUniqueIdentifier": "orderId",
            "OrderLegStatus": "orderStatus",
            "BoLegDetails": "algoid",
            "IsSpread": "productType",
            "BoEntryOrderId": "",
            "ExchangeOrderID": "exchOrderId",
            "MessageCode": "algoid",
            "MessageVersion": "productType",
            "TokenID": "algoid",
            "ApplicationType": "productType",
            "SequenceNumber": "productType",
            "IsAMO": "productType",
            "Broker": "Broker",
            "ClientName": "ClientName",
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
            "Broker": "Broker",
            "ClientName":"ClientName"
        }

        self.mos = mos

    def __call__(self, *args, **kwargs):
        return {mapKey: self.mos[mapVal] for mapKey, mapVal in self.__MappingMargin.items() if
                mapVal in self.mos.keys()} | self.__redundant_data

