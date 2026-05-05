
from .__mappings import MappingOrderBook, MappingMargin, log_response
import logging
import datetime
logger = logging.getLogger(__name__)

class FromFPAISA:

    @staticmethod
    def login(response: dict, **kwargs):
        client_formal_name = kwargs.get('client_formal_name')
        if response:
            status_description = response.get('head', {}).get('StatusDescription', '').lower()
            if status_description == 'success':
                result = {'type': 'success'}
            else:
                result = {'type': 'failed'}
            result['description'] = response.get('head', {}).get('StatusDescription', "No description provided.")
        else:
            result = {'type': 'failed', 'description': 'No response provided.'}

        result['ClientName'] = client_formal_name
        return result

    def place_order(response, **kwargs):
        userid = kwargs.get('userid')
        client_formal_name = kwargs.get('client_formal_name')
        if response['head']['statusDescription'] == 'Success':
            log_response(f"FPAISA: {userid} Order placed!!")
            response['AppOrderID'] = response['body']['BrokerOrderID']
            response['type'] = response['body']['ExchType'].lower()
            return response
        else:
            response['AppOrderID'] = response.get('uniqueorderid', 0)
            response['type'] = response['body']['ExchType'].lower()
            log_response(f"FPAISA {userid} Error: PlaceOrder [{response['body']['message']}]")
            return response

    @staticmethod
    def modify_order(response, **kwargs):
        userid = kwargs.get('userid')
        return response

    @staticmethod
    def cancel_order(response, **kwargs):
        userid = kwargs.get('userid')
        return response

    @staticmethod
    def margin(response, **kwargs):
        userid = kwargs.get('userid')
        client_formal_name = kwargs.get('client_formal_name')
        if response['head']['statusDescription'] == 'Success':
            data = {
                'collateral': "0",
                'cashAvailable': str(response['body']['EquityMargin'][0]['NetAvailableMargin']),
                'unrealizedMTM':"0",
                'realizedMTM': "0",
                'marginUtilized' : str(response['body']['EquityMargin'][0]['MarginUtilized']),
                'Broker': 'FPAISA',
                'netMarginAvailable' :str(response['body']['EquityMargin'][0]['NetAvailableMargin']),
                'MTM': "0",
                "ClientName":client_formal_name
            }
            return {userid:data}
        else:
            return response['head']['statusDescription']

    @staticmethod
    def orderbook(response, **kwargs):
        userid = kwargs.get('userid')
        client_formal_name = kwargs.get('client_formal_name')
        try:
            data = response['body']['OrderBookDetail'] if response['body']['Message'] == 'Success' else None
            returning_response = [MappingOrderBook(mos | {"Broker": "FPAISA", "ClientName": client_formal_name})() for
                                  mos in data] if data is not None else []
            for x in returning_response:
                if x['OrderSide']== 'B':
                    x['OrderSide'] = 'BUY'
                elif x['OrderSide']== 'S':
                    x['OrderSide'] = 'SELL'
                if x['OrderType'] == 'I':
                    x['OrderType'] = 'INTRADAY'
                elif x['OrderType'] == 'D':
                    x['OrderType'] = 'DELIVERY'  
            return returning_response
        except Exception as e:
            logger.warning(f'{e} - {datetime.datetime.now()}')
            log_response(f"FPAISA Client Error: OrderBook Error in client {userid}")
            return []

        return mapped_data_list

    @staticmethod
    def tradebook(response, **kwargs):
        userid = kwargs.get('userid')
        client_formal_name = kwargs.get('client_formal_name')
        try:
            data = []
            if response['head']['statusDescription'] == 'Success' and response['body']['TradeBookDetail'] is not None:
                for x in response['body']['TradeBookDetail']:
                    print('here')
                    tdict = {"Broker": 'FPAISA',
                             'TradingSymbol': "EQ",
                             "ClientName": client_formal_name,
                             "LoginID": userid,
                             "ClientID": userid,
                             "AppOrderID": x['ExchOrderID'],
                             "OrderReferenceID": "",
                             "GeneratedBy": "FPAISA",
                             "ExchangeOrderID": x['ExchOrderID'],
                             "OrderCategoryType": x['TradeType'],
                             "ExchangeSegment": x['Exch'],
                             "ExchangeInstrumentID": x['ExchangeTradeID'],
                             "OrderSide": x['BuySell'],
                             "OrderType": 'NA',
                             "ProductType": x['BuySell'],
                             "TimeInForce": 'NA',
                             "OrderPrice": x['Rate'],
                             "OrderQuantity": x['Qty'],
                             "OrderStopPrice": 'NA',
                             "OrderStatus": 'NA',
                             "OrderAverageTradedPrice": x['Rate'],
                             "LeavesQuantity": 'NA',
                             "CumulativeQuantity": x['Qty'],
                             "OrderDisclosedQuantity": 0,
                             "OrderGeneratedDateTime": 'NA',
                             "ExchangeTransactTime": x['ExchangeTradeTime'],
                             "LastUpdateDateTime": x['ExchangeTradeTime'],
                             "OrderUniqueIdentifier": x['ExchOrderID'],
                             "OrderLegStatus": "SingleOrderLeg",
                             "LastTradedPrice": x['Rate'],
                             "LastTradedQuantity": x['Qty'],
                             "LastExecutionTransactTime": x['ExchangeTradeTime'],
                             "ExecutionID": x['ExchangeTradeID'],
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
            logger.warning(f'{e} - {datetime.datetime.now()}')
            log_response(f"FPAISA Client Error: TradeBook Error in client {userid}")
            log_response(f"FPAISA ERROR: {e} RESPONSE: {response}")

    @staticmethod
    def holdings(response, **kwargs):
        userid = kwargs.get('userid')
        client_formal_name = kwargs.get('client_formal_name')
        returning_dict = {}
        if response['body']['Data'] is not None:
            for x in response['body']['Data']:
                cdict = {'AuthorizeQuantity': 0,
                         "ClientName": client_formal_name,
                         'Broker': 'FPAISA',
                         'ScripName': x['FullName'],
                         'BuyAvgPrice': x['AvgRate'],
                         'ClientId': userid,
                         'CollateralQuantity': x['PoolQty'],
                         'CollateralValuationType': 'NA',
                         'CreatedBy': userid,
                         'CreatedOn': 'NA',
                         'ExchangeBSEInstrumentId': x['Symbol'],
                         'ExchangeMSEInstrumentId': 0,
                         'ExchangeNSEInstrumentId': 0,
                         'Haircut': 0,
                         'HoldingQuantity': x['Quantity'],
                         'HoldingType': 2,
                         'ISIN': 'NA',
                         'IsBuyAvgPriceProvided': True if x['AvgRate'] != 0 else False,
                         'IsCollateralHolding': True if x['CurrentPrice'] != 0 else False,
                         'IsNeedToDelete': True,
                         'IsPledgeHolding': True,
                         'LastUpdatedBy': userid,
                         'LastUpdatedOn': 'NA',
                         'PledgeQuantity': x["PoolQty"],
                         'RMSHoldingId': 'NA',
                         'UsedQuantity': x["Quantity"]}
                returning_dict[x['BseCode']] = cdict
            return {"Holdings": returning_dict}
        else:
            log_response(f"FPAISA Client Error: Holdings Error in client {userid}")
            log_response(f"FPAISA RESPONSE: {response}")
            return []

    @staticmethod
    def positions(response, **kwargs):
        client_formal_name = kwargs.get('client_formal_name')
        userid = kwargs.get('userid')
        try:
            returning_list = []
            if response['head']['statusDescription'] == 'Success' and response['body']['NetPositionDetail'] is not None:
                for x in response['body']['NetPositionDetail']:
                    rdict = {
                        "ClientName": client_formal_name,
                        "AccountID": userid,
                        "TradingSymbol": "EQ",
                        "ExchangeSegment": x['Exch'],
                        "ExchangeInstrumentId": "14894",
                        "ProductType": x['OrderFor'],
                        "Marketlot": "NA",
                        "Multiplier": "NA",
                        "BuyAveragePrice": x["BuyAvgRate"],
                        "SellAveragePrice": x["SellAvgRate"],
                        "OpenBuyQuantity": x["BuyQty"],
                        "OpenSellQuantity": x["SellQty"],
                        "Quantity": float(x['BuyQty']) - float(x['SellQty']),
                        "BuyAmount": "buyamount",
                        "SellAmount": "sellamount",
                        "NetAmount": 'NA',
                        "UnrealizedMTM": (float(x['BuyQty']) * float(x['LTP'])) - (float(x['BuyQty']) * float(x['BuyAvgRate'])),
                        "RealizedMTM": x['MTOM'],
                        "MTM": x['MTOM'],
                        "BEP": "NA",
                        "SumOfTradedQuantityAndPriceBuy": x['BuyValue'],
                        "SumOfTradedQuantityAndPriceSell": x['SellValue'],
                        "StatisticsLevel": "ParentLevel",
                        "IsInterOpPosition": 'NA',
                        "childPositions": 'NA',
                        "MessageCode": 'NA',
                        "MessageVersion": 'NA',
                        "TokenID": x['ScripName'],
                        "ApplicationType": 'NA',
                        "SequenceNumber": 'NA',
                        "Broker": "FPAISA"
                    }
                    returning_list.append(rdict)
                return returning_list
            else:
                log_response(f"FPAISA: {userid} get_positions failed!!")
                return []
        except Exception as e:
            log_response(f"FPAISA: {userid} get_positions failed!!")

    @staticmethod
    def convert_positions(response, **kwargs):
        userid = kwargs.get('userid')
        return response
