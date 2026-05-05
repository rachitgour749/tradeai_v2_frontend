import pprint
from pathlib import Path
from TTTFEPS.settings import BASE_DIR
from sqlalchemy import create_engine, text
import re
# BASE_DIR = Path(__file__).resolve().parent.parent
from .__mappings import MappingOrderBook, MappingMargin, log_response
import logging

logger = logging.getLogger(__name__)
class FromMOSWAL:

    @staticmethod
    def login(response, **kwargs):
        client_formal_name = kwargs.get('client_formal_name')
        response["type"] = 'success' if response['status'] == 'SUCCESS' else "error"
        response['ClientName'] = client_formal_name
        response['description'] = response.get('message', "Something went wrong.")
        return response

    @staticmethod
    def place_order(response, **kwargs):
        userid = kwargs.get('userid')
        client_formal_name = kwargs.get('client_formal_name')
        if 'status' in response and response['status'] == 'SUCCESS':
            log_response(f"MOSWL: {userid} Order placed!!")
            response['AppOrderID'] = response['uniqueorderid']
            response['type'] = response['status'].lower()
            response['ClientName'] = client_formal_name
            return response
        else:
            response['AppOrderID'] = response.get('uniqueorderid', 0)
            response['type'] = response['status'].lower()
            log_response(f"MOSWL {userid} Error: PlaceOrder [{response['message']}]")
            return response

    @staticmethod
    def modify_order(response, **kwargs):
        userid = kwargs.get('userid')

        log_response(f"MOSWL: {response['message']} for {userid}")
        return response

    @staticmethod
    def cancel_order(response, **kwargs):
        userid = kwargs.get('userid')
        return response

    @staticmethod
    def margin(response, **kwargs):
        userid = kwargs.get('userid')
        client_formal_name = kwargs.get('client_formal_name')

        try:
            data = response.get('data') if response.get('status') == 'SUCCESS' else None
            if data is None:
                 log_response(f"MOSWL Client Error: Margin Data is None for {userid}. Response: {response}")
                 return {userid: {}}

            collateral_data = next((x for x in data if x['srno'] == 220), None)
            cash_available = next((x for x in data if x['srno'] == 201), None)
            unrealized_MTM = next((x for x in data if x['srno'] == 600), None)
            realized_MTM = next((x for x in data if x['srno'] == 700), None)

            margin_usage_cash = next((x['amount'] for x in data if x['srno'] == 301), 0)
            margin_usage_fo = next((x['amount'] for x in data if x['srno'] == 321), 0)
            margin_usage_currency = next((x['amount'] for x in data if x['srno'] == 340), 0)
            margin_usage_commodity = next((x['amount'] for x in data if x['srno'] == 360), 0)

            margin_utilized = margin_usage_cash + margin_usage_fo + margin_usage_currency + margin_usage_commodity
            
            # Safety check for cash_available and collateral_data
            cash_amt = cash_available['amount'] if cash_available else 0
            coll_amt = collateral_data['amount'] if collateral_data else 0
            
            netMarginAvailablestr = round((cash_amt + coll_amt) - margin_utilized, 2)
            
            margin_dict = {
                'Bal': next((x['amount'] for x in data if x['srno'] == 102), None),
                'collateral': str(coll_amt),
                'cashAvailable': str(cash_amt),
                'unrealizedMTM': str(unrealized_MTM['amount'] if unrealized_MTM else 0),
                'realizedMTM': str(realized_MTM['amount'] if realized_MTM else 0),
                'marginUtilized' : str(margin_utilized),
                'Broker': 'MOSWAL',
                'netMarginAvailable' : str(netMarginAvailablestr),
                'ClientName': client_formal_name
            }
            return {userid: MappingMargin(margin_dict)()}
            
        except Exception as e:
            log_response(f"MOSWL Client Error: Margin Exception in client {userid}: {e}\nMOSWL RESPONSE: {response}")
            return {userid: {}}

    @staticmethod
    def orderbook(response, **kwargs):
        userid = kwargs.get('userid')
        client_formal_name = kwargs.get('client_formal_name')
        try:
            data = response['data'] if response['status'] == 'SUCCESS' else None
            returning_response = [MappingOrderBook(mos | {"Broker": "MOSWAL", "ClientName": client_formal_name})() for
                                  mos in data] if data is not None else []
            for x in returning_response:
                if x['TradingSymbol'][-2:] == 'EQ':
                    x['TradingSymbol'] = x['TradingSymbol'][:-3]
                if x['OrderStatus'] == 'Traded':
                    x['OrderStatus'] = 'Executed'
                elif x['OrderStatus'] == 'Error':
                    x['OrderStatus'] = 'Rejected'
                elif x['OrderStatus'] == 'Cancel':
                    x['OrderStatus'] = 'Cancelled'
                elif x['OrderStatus'] == 'Confirm':
                    x['OrderStatus'] = 'Pending'
                else:
                    pass
                if x['ProductType'] == 'VALUEPLUS':
                    x['ProductType'] = 'INTRADAY'
                elif x['ProductType'] == 'NORMAL':          
                    x['ProductType'] =  'DELIVERY'
            return returning_response
        except Exception as e:
            log_response(f"MOSWL Client Error: OrderBook Error in client {userid}")
            log_response(f"MOSWL ERROR: {e} RESPONSE: {response}")
            return []

    @staticmethod
    def tradebook(response, **kwargs):
        userid = kwargs.get('userid')
        client_formal_name = kwargs.get('client_formal_name')
        try:
            data = []
            if response['status'] == 'SUCCESS' and response['data'] is not None:
                for x in response['data']:
                    tdict = {"Broker": 'MOSWAL',
                             'TradingSymbol': x['symbol'][:-3] if " EQ" in x['symbol'] else x['symbol'],
                             "ClientName": client_formal_name,
                             "LoginID": x['clientid'],
                             "ClientID": x['clientid'],
                             "AppOrderID": x['uniqueorderid'],
                             "OrderReferenceID": "",
                             "GeneratedBy": "MSWAPI",
                             "ExchangeOrderID": x['orderid'],
                             "OrderCategoryType": x['producttype'],
                             "ExchangeSegment": x['exchange'],
                             "ExchangeInstrumentID": x['symboltoken'],
                             "OrderSide": x['buyorsell'],
                             "OrderType": 'NA',
                             "ProductType": FromMOSWAL.get_product_type(x['producttype']),
                             "TimeInForce": 'NA',
                             "OrderPrice": x['tradeprice'],
                             "OrderQuantity": x['tradeqty'],
                             "OrderStopPrice": 'NA',
                             "OrderStatus": 'NA',
                             "OrderAverageTradedPrice": x['tradevalue'],
                             "LeavesQuantity": 'NA',
                             "CumulativeQuantity": x['tradeqty'],
                             "OrderDisclosedQuantity": 0,
                             "OrderGeneratedDateTime": 'NA',
                             "ExchangeTransactTime": x['tradetime'],
                             "LastUpdateDateTime": x['tradetime'],
                             "OrderUniqueIdentifier": x['orderid'],
                             "OrderLegStatus": "SingleOrderLeg",
                             "LastTradedPrice": x['tradeprice'],
                             "LastTradedQuantity": x['tradeqty'],
                             "LastExecutionTransactTime": x['tradetime'],
                             "ExecutionID": x['tradeno'],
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
            log_response(f"MOSWL Client Error: TradeBook Error in client {userid}")
            log_response(f"MOSWL ERROR: {e} RESPONSE: {response}")
    @staticmethod
    def holdings(response, **kwargs):
        userid = kwargs.get('userid')
        client_formal_name = kwargs.get('client_formal_name')
        returning_dict = {}
        if 'data' in response and response['data'] is not None:
            for x in response['data']:
                cdict = {'AuthorizeQuantity': 0,
                         "ClientName": client_formal_name,
                         'Broker': 'MOSWAL',
                         'ScripName': x['scripname'][:-3] if " EQ" in x['scripname'] else x['scripname'],
                         'BuyAvgPrice': x['buyavgprice'],
                         'ClientId': x['clientcode'],
                         'CollateralQuantity': x['collateralquantity'],
                         'CollateralValuationType': 'NA',
                         'CreatedBy': x['clientcode'],
                         'CreatedOn': 'NA',
                         'ExchangeBSEInstrumentId': x['bsesymboltoken'],
                         'ExchangeMSEInstrumentId': 0,
                         'ExchangeNSEInstrumentId': x['nsesymboltoken'],
                         'market_value': "0",
                         'profit_and_loss': "0",
                         'LTP': "0",
                         'Haircut': 0,
                         'HoldingQuantity': x['dpquantity'],
                         'HoldingType': 2,
                         'ISIN': x['scripisinno'],
                         'IsBuyAvgPriceProvided': True if x['buyavgprice'] != 0 else False,
                         'IsCollateralHolding': True if x['collateralquantity'] != 0 else False,
                         'IsNeedToDelete': False if x['dpquantity'] != 0 else True,
                         'IsPledgeHolding': False if x['poaquantity'] != 0 else True,
                         'LastUpdatedBy': x['clientcode'],
                         'LastUpdatedOn': 'NA',
                         'PledgeQuantity': x["poaquantity"],
                         'RMSHoldingId': 'NA',
                         'UsedQuantity': x["outstandingquantity"]}
                returning_dict[x['scripisinno']] = cdict
            return {"Holdings": returning_dict}
        else:
            log_response(f"MOSWL Client Error: Holdings Error in client {userid}")
            log_response(f"MOSWL RESPONSE: {response}")
            return []

    @staticmethod
    def positions(response, **kwargs):        
        client_formal_name = kwargs.get('client_formal_name')
        userid = kwargs.get('userid')
        returning_list = []

        if 'status' in response and response['status'] == 'SUCCESS' and response['data'] is not None:
            for x in response['data']:
                cf_buy_qty = int(x.get('cfbuyquantity', 0))
                cf_sell_qty = int(x.get('cfsellquantity', 0))
                buy_quantity = int(x.get('buyquantity', 0))
                sell_quantity = int(x.get('sellquantity', 0))
                day_buy_qty = int(x.get('daybuyquantity', 0))
                day_sell_qty = int(x.get('daysellquantity', 0))
                LTP = float(x.get('LTP', 0))

                cf_buy_amt = float(x.get('cfbuyamount', 0))
                cf_sell_amt = float(x.get('cfsellamount', 0))
                day_buy_amt = float(x.get('daybuyamount', 0))
                day_sell_amt = float(x.get('daysellamount', 0))
                buy_amount = float(x.get('buyamount', 0))
                sell_amount = float(x.get('sellamount', 0))

                # Symbol cleanup
                symbol = x['symbol'].replace(" EQ", "") if " EQ" in x['symbol'] else x['symbol']
                symbol = re.sub(r"(\d{2})-(\w+)-(\d{4})", r"\1 \2 \3", symbol)

                # Fetch lot size from DB
                scrip_code = x['symboltoken']
                sql = f"""select LotSize from Scripbook where Scripcode={scrip_code} and name like '%{symbol}%';"""
                with create_engine(f'sqlite:///{BASE_DIR / "db.sqlite3"}').connect() as connection:
                    result = connection.execute(text(sql)).scalar()
                    LotSize = result if result else 1

                # Buy/Sell avg price
                if cf_buy_qty > 0:
                    buy_avg_price = round(cf_buy_amt / cf_buy_qty, 2)
                elif day_buy_qty > 0:
                    buy_avg_price = round(day_buy_amt / day_buy_qty, 2)
                else:
                    buy_avg_price = 0.0

                if cf_sell_qty > 0:
                    sell_avg_price = round(cf_sell_amt / cf_sell_qty, 2)
                elif day_sell_qty > 0:
                    sell_avg_price = round(day_sell_amt / day_sell_qty, 2)
                else:
                    sell_avg_price = 0.0

                # Realized and Unrealized MTM
                realized_mtm_cf = 0
                unrealized_mtm_cf = 0
                realized_mtm_day = 0
                unrealized_mtm_day = 0

                if cf_buy_qty == cf_sell_qty:
                    realized_mtm_cf = (cf_sell_amt - cf_buy_amt)
                elif cf_buy_qty > cf_sell_qty:
                    realized_mtm_cf = (cf_sell_qty * (sell_avg_price - buy_avg_price))
                    unrealized_mtm_cf = (LTP - buy_avg_price) * (cf_buy_qty - cf_sell_qty)
                else:
                    realized_mtm_cf = (cf_buy_qty * (sell_avg_price - buy_avg_price))
                    unrealized_mtm_cf = (sell_avg_price - LTP) * (cf_sell_qty - cf_buy_qty)

                if day_buy_qty == day_sell_qty:
                    realized_mtm_day = (day_sell_amt - day_buy_amt)
                elif day_buy_qty > day_sell_qty:
                    realized_mtm_day = (day_sell_qty * (sell_avg_price - buy_avg_price))
                    unrealized_mtm_day = (LTP - buy_avg_price) * (day_buy_qty - day_sell_qty)
                else:
                    realized_mtm_day = (day_buy_qty * (sell_avg_price - buy_avg_price))
                    unrealized_mtm_day = (sell_avg_price - LTP) * (day_sell_qty - day_buy_qty)

                if x['exchange'] == 'MCX' and LotSize:
                    realized_mtm_day *= LotSize
                    unrealized_mtm_day *= LotSize

                realized_mtm = round(realized_mtm_cf + realized_mtm_day, 2)
                unrealizedMTM = round(unrealized_mtm_cf + unrealized_mtm_day, 2)

                # MTM total
                mtm = realized_mtm + unrealizedMTM

                rdict = {
                    "ClientName": client_formal_name,
                    "AccountID": x['clientcode'],
                    "TradingSymbol": symbol,
                    "ExchangeSegment": x['exchange'],
                    "ExchangeInstrumentId": x['symboltoken'],
                    "ProductType": FromMOSWAL.get_product_type(x['productname']),
                    "Marketlot": "NA",
                    "Multiplier": "NA",
                    "BuyAveragePrice": str(buy_avg_price),
                    "SellAveragePrice": str(sell_avg_price),
                    "OpenBuyQuantity": str(day_buy_qty if day_buy_qty > 0 else buy_quantity),
                    "OpenSellQuantity": str(day_sell_qty if day_sell_qty > 0 else sell_quantity),
                    "Quantity": str(buy_quantity - sell_quantity),
                    "BuyAmount": str(buy_amount),
                    "SellAmount": str(sell_amount),
                    "NetAmount": 'NA',
                    "RealizedMTM": str(realized_mtm),
                    "UnrealizedMTM": str(unrealizedMTM),
                    "MTM": str(round(mtm, 2)),
                    "BEP": "NA",
                    "SumOfTradedQuantityAndPriceBuy": str(day_buy_amt),
                    "SumOfTradedQuantityAndPriceSell": str(day_sell_amt),
                    "StatisticsLevel": "ParentLevel",
                    "IsInterOpPosition": 'NA',
                    "childPositions": 'NA',
                    "MessageCode": 'NA',
                    "MessageVersion": 'NA',
                    "TokenID": x['symboltoken'],
                    "ApplicationType": 'NA',
                    "SequenceNumber": 'NA',
                    "Broker": "MOSWAL",
                    "LotSize": LotSize
                }

                returning_list.append(rdict)

            return returning_list

        else:
            log_response(f"MOSWL: {userid} get_positions failed!!")
            return []


    # def positions(response, **kwargs):
    #     client_formal_name = kwargs.get('client_formal_name')
    #     userid = kwargs.get('userid')
    #     returning_list = []
    #     if 'status' in response and response['status'] == 'SUCCESS' and response['data'] is not None:
    #         for x in response['data']:
    #             rdict = {
    #                 "ClientName": client_formal_name,
    #                 "AccountID": x['clientcode'],
    #                 "TradingSymbol": x['symbol'][:-3] if " EQ" in x['symbol'] else x['symbol'],
    #                 "ExchangeSegment": x['exchange'],
    #                 "ExchangeInstrumentId": x['symboltoken'],
    #                 "ProductType": FromMOSWAL.get_product_type(x['productname']),
    #                 "Marketlot": "NA",
    #                 "Multiplier": "NA",
    #                 "BuyAveragePrice": str(float(x['buyamount']) / float(x['buyquantity']) if float(x['buyquantity']) != 0 else "0"),
    #                 "SellAveragePrice": str(float(x['sellamount']) / float(x['sellquantity']) if float(x['sellquantity']) != 0 else "0"),
    #                 "OpenBuyQuantity": str(x["daybuyquantity"]),
    #                 "OpenSellQuantity": str(x["daysellquantity"]),
    #                 "Quantity": str(x['buyquantity'] - x['sellquantity']),
    #                 "BuyAmount": str(x['buyamount']),
    #                 "SellAmount": str(x['sellamount']),
    #                 "NetAmount": 'NA',
    #                 # "UnrealizedMTM": str(round((float(x['buyquantity']) * float(x['LTP']) - float(x['buyamount']))
    #                 #                 if float(x['buyquantity']) != 0
    #                 #                 else (float(x['sellquantity']) * float(x['LTP']) - float(x['sellamount'])), 2)),
    #                 # "RealizedMTM": str(round(x['buyamount'] - x['sellamount'],2)),
    #                 "UnrealizedMTM": FromMOSWAL.mtm(x['buyquantity'], x['sellquantity'], x['buyamount'], x['sellamount'], x['LTP']),
    #                 "RealizedMTM": str(round(x['bookedprofitloss'],2)),
    #                 "MTM": FromMOSWAL.mtm(x['buyquantity'], x['sellquantity'], x['buyamount'], x['sellamount'], x['LTP']),
    #                 "BEP": "NA",
    #                 "SumOfTradedQuantityAndPriceBuy": str(x['daybuyamount']),
    #                 "SumOfTradedQuantityAndPriceSell": str(x['daysellamount']),
    #                 "StatisticsLevel": "ParentLevel",
    #                 "IsInterOpPosition": 'NA',
    #                 "childPositions": 'NA',
    #                 "MessageCode": 'NA',
    #                 "MessageVersion": 'NA',
    #                 "TokenID": x['symboltoken'],
    #                 "ApplicationType": 'NA',
    #                 "SequenceNumber": 'NA',
    #                 "Broker": "MOSWAL"
    #             }
    #             returning_list.append(rdict)
    #         return returning_list
    #     else:
    #         log_response(f"MOSWL: {userid} get_positions failed!!")
    #         return []

    @staticmethod
    def convert_positions(response, **kwargs):
        userid = kwargs.get('userid')
        return response
    
    @staticmethod
    def mtm(buyquantity, sellquantity, buyamount, sellamount, ltp):
        try:

            buyquantity = int(buyquantity)
            sellquantity = int(sellquantity)
            buyamount = float(buyamount)
            sellamount = float(sellamount)
            ltp = float(ltp)

            if buyquantity > sellquantity:
                # Long position
                net_qty = buyquantity - sellquantity
                avg_buy_price = buyamount / buyquantity if buyquantity else 0
                mtm = (ltp - avg_buy_price) * net_qty
            elif sellquantity > buyquantity:
                # Short position
                net_qty = sellquantity - buyquantity
                avg_sell_price = sellamount / sellquantity if sellquantity else 0
                mtm = (avg_sell_price - ltp) * net_qty
            else:
                # Fully squared off
                mtm = (sellamount - buyamount)

            return str(round(mtm, 2))
        except Exception:
            return "0"



    @staticmethod
    def get_product_type(x):
        if x == 'VALUEPLUS':
            return 'INTRADAY'
        elif x == 'NORMAL':          
           return 'DELIVERY'
        else:
            return x