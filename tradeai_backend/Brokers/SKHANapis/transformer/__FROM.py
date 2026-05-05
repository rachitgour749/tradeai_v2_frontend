import pprint
from .__mappings import MappingMargin, MappingOrderBook
class FromSHAREKHAN:

    @staticmethod
    def login(response, **kwargs):
        client_formal_name = kwargs.get('client_formal_name')
        response["type"] = 'success' if response['status'] == 200 else "error"
        response['ClientName'] = client_formal_name
        response['description'] = response.get('message', "Something went wrong -SHAREKHAN.")
        return response

    @staticmethod
    def place_order(response, **kwargs):
        userid = kwargs.get('userid')
        client_formal_name = kwargs.get('client_formal_name')
        if response is not None and response.get('status', False):
            if 'data' in response and response['data'] is not None and 'orderId' in response['data']:
                response['AppOrderID'] = response['data']['orderId']
                response['type'] = response['status']
                response['ClientName'] = client_formal_name
                return response
        else:
            response['AppOrderID'] = response.get('errormsg', 0)
            response['type'] = response['status']
            return response
    
    @staticmethod
    def margin(response, **kwargs):
        userid = kwargs.get('userid')
        client_formal_name = kwargs.get('client_formal_name')

        data = response['data'][0] if response['status'] == 200 else None
        margin_dict = {'Bal': data['currentCashBalance']} | {
            "Broker": "SHAREKHAN", "ClientName": client_formal_name} if data is not None else {}
        if not margin_dict:
            print(f"SHAREKHAN Client Error: Margin Error in client {userid}\\SHAREKHAN RESPONSE: {response}")
        return {userid: MappingMargin(margin_dict)()}
    
    @staticmethod
    def orderbook(response, **kwargs):
        userid = kwargs.get('userid')
        client_formal_name = kwargs.get('client_formal_name')
        try:
            data = response['data'] if response['status'] == 200 else None
            returning_response = [MappingOrderBook(mos | {"Broker": "SHAREKHAN",
                                                        "ClientName": client_formal_name})() for
                                  mos in data] if data is not None else []
            return returning_response
        except Exception as e:
            return []
    
    @staticmethod
    def tradebook(response, **kwargs):
        userid = kwargs.get('userid')
        client_formal_name = kwargs.get('client_formal_name')
        try:
            data = []
            if response['status'] == 200 and response['data'] is not None and response['data'] != 'no_records':
                for x in response['data']:
                    tdict = {"Broker": 'SHAREKHAN',
                             'TradingSymbol': x['tradingSymbol'],
                             "ClientName": client_formal_name,
                             "LoginID": userid,
                             "ClientID": userid,
                             "AppOrderID": userid,
                             "OrderReferenceID": userid,
                             "GeneratedBy": "SHAREKHAN",
                             "ExchangeOrderID": userid,
                             "OrderCategoryType": 'buyorsell',
                             "ExchangeSegment": x['exchange'],
                             "ExchangeInstrumentID": x['s2Kid'],
                             "OrderSide": 'Trade',
                             "OrderType": 'NA',
                             "ProductType": 'NA',
                             "TimeInForce": 'NA',
                             "OrderPrice": x['buyRate'],
                             "OrderQuantity": x['buyQty'],
                             "OrderStopPrice": 'NA',
                             "OrderStatus": 'NA',
                             "OrderAverageTradedPrice": x['buyRate'],
                             "LeavesQuantity": 'NA',
                             "CumulativeQuantity": x['buyQty'],
                             "OrderDisclosedQuantity": 0,
                             "OrderGeneratedDateTime": 'NA',
                             "ExchangeTransactTime": 'NA',
                             "LastUpdateDateTime": 'NA',
                             "OrderUniqueIdentifier": 'NA',
                             "OrderLegStatus": "SingleOrderLeg",
                             "LastTradedPrice": x['buyRate'],
                             "LastTradedQuantity": x['buyQty'],
                             "LastExecutionTransactTime": 'NA',
                             "ExecutionID": x['s2Kid'],
                             "ExecutionReportIndex": 'NA',
                             "IsSpread": False,
                             "MessageCode": 'NA',
                             "MessageVersion": 'NA',
                             "TokenID": 'NA',
                             "ApplicationType": 'NA',
                             "SequenceNumber": 'NA'
                             }
                    data.append(tdict)
                    del tdict
                return data
            else:
                return []
        except Exception as e:
            print(e)
            return []
    