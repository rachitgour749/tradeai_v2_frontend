
from .__mappings import MappingOrderBook, MappingMargin, log_response
from pathlib import Path
from TTTFEPS.settings import BASE_DIR
from sqlalchemy import create_engine, text


class Manipulation:
    def orderStatus(status:str)->str:
        status_mapping = {
            'OPEN': 'Pending',
            'COMPLETE': 'Executed',
            'REJECTED': 'Rejected',
            'CANCELLED': 'Cancelled',
            'TRIGGER PENDING':'Pending'
        }
        return status_mapping.get(status.upper(), status)
            
    def orderType(type:str)->str:
        order_type_mapping = {
            'MARKET': 'Market',
            'LIMIT': 'Limit',
            'STOPLOSS_LIMIT': 'StopLimit',
            'STOPLOSS_MARKET': 'StopMarket'
        }
        return order_type_mapping.get(type.upper(), type)

class FromAngelOneApis:
    @staticmethod
    def login(response, **kwargs):
        client_formal_name = kwargs.get('client_formal_name')
        response["type"] = 'success' if response['message'] == 'SUCCESS' else "error"
        response['ClientName'] = client_formal_name
        response['description'] = response.get('message', "Something went wrong - ANGEL ONE.")
        if response['message'] == 'SUCCESS':
            log_response(f"ANGELONE: Logged in!! ({client_formal_name})")
        else:
            log_response(f"ANGELONE: Login Failed!!")
        return response


    @staticmethod
    def place_order(response, **kwargs):
        userid = kwargs.get('userid')
        client_formal_name = kwargs.get('client_formal_name')
        if response is not None and response.get('status', False):
            if 'data' in response and response['data'] is not None and 'orderid' in response['data']:
                response['AppOrderID'] = response['data']['uniqueorderid']
                response['type'] = response['status']
                response['ClientName'] = client_formal_name
                return response
        else:
            response['AppOrderID'] = 0
            response['type'] = response['status']
            return response
        
    @staticmethod
    def modify_order(response, **kwargs):
        userid = kwargs.get('userid')
        log_response(f"ANGELONE: {response['message']} for {userid}")
        return response
    
    @staticmethod
    def cancel_order(response, **kwargs):
        userid = kwargs.get('userid')
        return response
    
    @staticmethod
    def margin(response, **kwargs):
        userid = kwargs.get('userid')
        client_formal_name = kwargs.get('client_formal_name')
        data = response['data'] if response['message'] == 'SUCCESS' else None
        margin_dict = {'Bal': str(data['availablecash'])} | {
            "Broker": "ANGELONE", "ClientName": client_formal_name,
            "net": data['net'], "margin_utilized": data["utiliseddebits"]} if data is not None else {}
        if not margin_dict: log_response(f"ANGELONE Client Error: Margin Error in client {userid}\\ANGELONE RESPONSE: {response}")
        return {userid: MappingMargin(margin_dict)()}
    
    @staticmethod
    def orderbook(response, **kwargs):
        userid = kwargs.get('userid')
        client_formal_name = kwargs.get('client_formal_name')
        client_id = kwargs.get('client_id')
        data = []
        try:            
            if response['message'] == 'SUCCESS' and response['data'] is not None:
                for x in response['data']:
                    try :
                        value = x['producttype']
                        mapping = {"CARRYFORWARD": "DELIVERY" }
                        productType = mapping.get(value.upper(), value.upper())
                        tdict = {
                            "LoginID": userid,
                            "ClientID": client_id,
                            "Variety": x["variety"],
                            "AppOrderID": x["orderid"],
                            "OrderReferenceID": 0,
                            "OrderCategoryType": x["variety"],
                            "ExchangeSegment": x["exchange"],
                            "ExchangeInstrumentID": x["symboltoken"],
                            "OrderSide": x["transactiontype"],
                            "OrderType": Manipulation.orderType(x["ordertype"]),
                            "ProductType": productType,
                            "TimeInForce": "Day",
                            "OrderPrice": x["price"],
                            "OrderQuantity": int(x["quantity"]) if x.get("quantity") is not None else 0,
                            "OrderStopPrice": x["triggerprice"],
                            #"OrderStopPrice": x["stoploss"],
                            "OrderStatus": Manipulation.orderStatus(x["orderstatus"]),
                            "OrderAverageTradedPrice": x["averageprice"],
                            "LeavesQuantity": 0,
                            "CumulativeQuantity": x["filledshares"],
                            "OrderDisclosedQuantity": x["filledshares"],
                            "OrderGeneratedDateTime": x["updatetime"],
                            "ExchangeTransactTime": x["updatetime"],
                            "TradingSymbol": x["tradingsymbol"],
                            "LastUpdateDateTime": x["updatetime"],
                            "OrderExpiryDate": "0",
                            "CancelRejectReason": x["text"],
                            "OrderUniqueIdentifier": x["ordertag"],
                            "OrderLegStatus": Manipulation.orderStatus(x["orderstatus"]),
                            "BoLegDetails": 0,
                            "IsSpread": 0,
                            "ExchangeOrderID": x["exchangeorderid"],
                            "MessageCode": 0,
                            "MessageVersion": 0,
                            "TokenID": 0,
                            "ApplicationType": 0,
                            "SequenceNumber": 0,
                            "IsAMO": 0,
                            "Broker": "ANGELONE",
                            "ClientName": client_formal_name,
                            "LotSize": int(x["lotsize"]) if x.get("lotsize") is not None else 0
                        }
                        data.append(tdict)
                        del tdict
                    except Exception as e:
                        print(e)
                return data
            else:
                return []
        except Exception as e:
            print(e)
            return data
    
    @staticmethod
    def tradebook(response, **kwargs):
        userid = kwargs.get('userid')
        client_formal_name = kwargs.get('client_formal_name')
        try:
            data = []
            if response['message'] == 'SUCCESS' and response['data'] is not None:
                for x in response['data']:
                    value = x['producttype']
                    mapping = {"CARRYFORWARD": "DELIVERY" }
                    productType = mapping.get(value.upper(), value.upper())
                    tdict = {"Broker": 'ANGELONE',
                             'TradingSymbol': x['tradingsymbol'],
                             "ClientName": client_formal_name,
                             "LoginID": userid,
                             "ClientID": userid,
                             "AppOrderID": x['orderid'],
                             "OrderReferenceID": x['fillid'],
                             "GeneratedBy": "ANGELONE",
                             "ExchangeOrderID": x['orderid'],
                             "OrderCategoryType": productType,
                             "ExchangeSegment": x['exchange'],
                             "ExchangeInstrumentID": x['fillid'],
                             "OrderSide": x['transactiontype'],
                             "OrderType": 'NA',
                             "ProductType": x['producttype'],
                             "TimeInForce": 'NA',
                             "OrderPrice": x['tradevalue'],
                             "OrderQuantity": int(x['fillsize']),
                             "OrderStopPrice": 'NA',
                             "OrderStatus": 'NA',
                             "OrderAverageTradedPrice": x['tradevalue'],
                             "LeavesQuantity": 'NA',
                             "CumulativeQuantity": int(x['fillsize']),
                             "OrderDisclosedQuantity": int(x['fillsize']),
                             "OrderGeneratedDateTime": x['filltime'],
                             "ExchangeTransactTime": x['filltime'],
                             "LastUpdateDateTime": x['filltime'],
                             "OrderUniqueIdentifier": 'NA',
                             "OrderLegStatus": "SingleOrderLeg",
                             "LastTradedPrice": x['tradevalue'],
                             "LastTradedQuantity": int(x['fillsize']),
                             "LastExecutionTransactTime": x['filltime'],
                             "ExecutionID": x['orderid'],
                             "ExecutionReportIndex": 'NA',
                             "IsSpread": False,
                             "MessageCode": 'NA',
                             "MessageVersion": 'NA',
                             "TokenID": x['orderid'],
                             "ApplicationType": 'NA',
                             "SequenceNumber": 'NA'
                             }
                    data.append(tdict)
                    del tdict
                return data
            else:
                return []
        except Exception as e:
            return []
    @staticmethod
    def positions(response, **kwargs):
        client_formal_name = kwargs.get('client_formal_name')
        userid = kwargs.get('userid')
        returning_list = []

        if 'status' in response and response['message'] == 'SUCCESS' and response['data']:
            for res in response['data']:
                try:     
                    scrip_code = res.get('symboltoken')
                    symbol = res.get('symbolname')
                    ltp = float(res.get('ltp', 0))
                    cf_buy_qty = int(res.get('cfbuyqty', 0))
                    cf_sell_qty = int(res.get('cfsellqty', 0))
                    
                    if cf_buy_qty > 0 or cf_sell_qty > 0:
                        buy_quantity = cf_buy_qty
                        sell_quantity = cf_sell_qty
                        buy_avg_price = float(res.get('cfbuyavgprice', 0))
                        sell_avg_price = float(res.get('cfsellavgprice', 0))
                    else:
                        buy_quantity = int(res.get('buyqty', 0))
                        sell_quantity = int(res.get('sellqty', 0))
                        buy_avg_price = float(res.get('buyavgprice', 0))
                        sell_avg_price = float(res.get('sellavgprice', 0))

                    net_quantity = int(res.get('netqty', 0))
                    buy_amount = float(res.get('buyamount', 0))
                    sell_amount = float(res.get('sellamount', 0))

                    # MTM calculations
                    if buy_quantity == sell_quantity:
                        realized_mtm = (sell_avg_price - buy_avg_price) * buy_quantity
                        unrealized_mtm = 0
                    elif buy_quantity > 0 and sell_quantity == 0:
                        realized_mtm = 0
                        unrealized_mtm = (ltp - buy_avg_price) * buy_quantity
                    elif buy_quantity == 0 and sell_quantity > 0:
                        realized_mtm = 0
                        unrealized_mtm = (sell_avg_price - ltp) * sell_quantity
                    elif buy_quantity > sell_quantity:
                        realized_mtm = (sell_avg_price - buy_avg_price) * sell_quantity
                        unrealized_mtm = (ltp - buy_avg_price) * (buy_quantity - sell_quantity)
                    else:
                        realized_mtm = (sell_avg_price - buy_avg_price) * buy_quantity
                        unrealized_mtm = (sell_avg_price - ltp) * (sell_quantity - buy_quantity)

               
                    sql = f"""SELECT LotSize FROM Scripbook WHERE Scripcode='{scrip_code}' AND name LIKE '%{symbol}%';"""
                    with create_engine(f'sqlite:///{BASE_DIR / "db.sqlite3"}').connect() as connection:
                        result = connection.execute(text(sql)).scalar()
                        lot_size = result if result else res.get('lotsize', 1)
                    value = res.get('producttype', '').upper()
                    product_type = {"CARRYFORWARD": "DELIVERY"}.get(value, value)

                    rdict = {
                        "ClientName": client_formal_name,
                        "AccountID": userid,
                        "TradingSymbol": res['tradingsymbol'],
                        "ExchangeSegment": res['exchange'],
                        "ExchangeInstrumentId": scrip_code,
                        "ProductType": product_type,
                        "Marketlot": res.get('lotsize'),
                        "Multiplier": res.get('multiplier'),
                        "BuyAveragePrice": buy_avg_price,
                        "SellAveragePrice": sell_avg_price,
                        "OpenBuyQuantity": buy_quantity,
                        "OpenSellQuantity": sell_quantity,
                        "Quantity": float(net_quantity),
                        "BuyAmount": buy_amount,
                        "SellAmount": sell_amount,
                        "NetAmount": res.get('netprice', 0),
                        "RealizedMTM": str(round(realized_mtm, 2)),
                        "UnrealizedMTM": str(round(unrealized_mtm, 2)),
                        "MTM": str(round(realized_mtm + unrealized_mtm, 2)),
                        "BEP": "NA",
                        "SumOfTradedQuantityAndPriceBuy": buy_amount,
                        "SumOfTradedQuantityAndPriceSell": sell_amount,
                        "StatisticsLevel": "ParentLevel",
                        "IsInterOpPosition": 'NA',
                        "childPositions": 'NA',
                        "MessageCode": 'NA',
                        "MessageVersion": 'NA',
                        "TokenID": scrip_code,
                        "ApplicationType": 'NA',
                        "SequenceNumber": 'NA',
                        "Broker": "ANGELONE",
                        "LotSize": lot_size
                    }

                    returning_list.append(rdict)
                except Exception as e:
                    print(f"Error processing position: {e}")

            return returning_list
        else:
            return []



    # def positions(response, **kwargs):
    #     client_formal_name = kwargs.get('client_formal_name')
    #     userid = kwargs.get('userid')
    #     returning_list = []
    #     if 'status' in response and response['message'] == 'SUCCESS' and response['data'] is not None:
    #         for x in response['data']:
    #             value = x['producttype']
    #             mapping = {"CARRYFORWARD": "DELIVERY" }
    #             productType = mapping.get(value.upper(), value.upper())
    #             rdict = {
    #                 "ClientName": client_formal_name,
    #                 "AccountID": userid,
    #                 "TradingSymbol": x['tradingsymbol'],
    #                 "ExchangeSegment": x['exchange'],
    #                 "ExchangeInstrumentId": x['symboltoken'],
    #                 "ProductType": productType,
    #                 "Marketlot": x['lotsize'],
    #                 "Multiplier": x['multiplier'],
    #                 "BuyAveragePrice": x['buyavgprice'],
    #                 "SellAveragePrice": x['sellavgprice'],
    #                 "OpenBuyQuantity": x['buyqty'],
    #                 "OpenSellQuantity": x['sellqty'],
    #                 "Quantity": float(x['buyqty']) - float(x['sellqty']),
    #                 "BuyAmount": x['buyamount'],
    #                 "SellAmount": x['sellamount'],
    #                 "NetAmount": x['netprice'],
    #                 "UnrealizedMTM": str(round((float(x['buyqty']) * float(x['ltp'])) - (float(x['buyqty']) * float(x['buyamount'])), 2)),
    #                 "RealizedMTM": x['realised'],
    #                 "MTM": x['unrealised'],
    #                 "BEP": "NA",
    #                 "SumOfTradedQuantityAndPriceBuy": x['buyamount'],
    #                 "SumOfTradedQuantityAndPriceSell": x['sellamount'],
    #                 "StatisticsLevel": "ParentLevel",
    #                 "IsInterOpPosition": 'NA',
    #                 "childPositions": 'NA',
    #                 "MessageCode": 'NA',
    #                 "MessageVersion": 'NA',
    #                 "TokenID": x['symboltoken'],
    #                 "ApplicationType": 'NA',
    #                 "SequenceNumber": 'NA',
    #                 "Broker": "ANGELONE"
    #             }
    #             returning_list.append(rdict)
    #         return returning_list
    #     else:
    #         return []

    @staticmethod
    def holdings(response, **kwargs):
        userid = kwargs.get('userid')
        client_formal_name = kwargs.get('client_formal_name')
        returning_dict = {}
        if response['message'] == 'SUCCESS':
            for x in response['data']:
                cdict = {'AuthorizeQuantity': 0,
                         "ClientName": client_formal_name,
                         'Broker': 'ANGELONE',
                         'ScripName': x['tradingsymbol'][:-3] if " EQ" in x['tradingsymbol'] else x['tradingsymbol'],
                         'BuyAvgPrice': x['averageprice'],
                         'ClientId': userid,
                         'CollateralQuantity': x['collateralquantity'],
                         'CollateralValuationType': x['collateraltype'],
                         'CreatedBy': userid,
                         'CreatedOn': 'NA',
                         'ExchangeBSEInstrumentId': x['symboltoken'],
                         'ExchangeMSEInstrumentId': 0,
                         'ExchangeNSEInstrumentId': x['symboltoken'],
                         'market_value': "0",
                         'profit_and_loss': "0",
                         'LTP': "0",
                         'Haircut': x['haircut'],
                         'HoldingQuantity': x['quantity'],
                         'HoldingType': 2,
                         'ISIN': x['symboltoken'],
                         'IsBuyAvgPriceProvided': True if x['averageprice'] != 0 else False,
                         'IsCollateralHolding': True if x['collateralquantity'] != 0 else False,
                         'IsNeedToDelete': False if x['quantity'] != 0 else True,
                         'IsPledgeHolding': False if x['quantity'] != 0 else True,
                         'LastUpdatedBy': userid,
                         'LastUpdatedOn': 'NA',
                         'PledgeQuantity': x["quantity"],
                         'RMSHoldingId': 'NA',
                         'UsedQuantity': x["quantity"]}
                returning_dict[x['symboltoken']] = cdict
            return {"Holdings": returning_dict}
        else:
            log_response(f"ANGELONE Client Error: Holdings Error in client {userid}")
            log_response(f"ANGELONE RESPONSE: {response}")
            return []