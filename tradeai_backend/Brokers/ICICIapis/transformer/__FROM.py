
from .__mappings import MappingMargin, MappingOrderBook, log_response
from sqlalchemy import create_engine, text
from TTTFEPS.settings import BASE_DIR
from django.core.cache import cache
from datetime import datetime
class FromICICI:
    @staticmethod
    def login(response, **kwargs):
        print(response)
        client_formal_name = kwargs.get('client_formal_name')
        response["type"] = 'success'
        response['ClientName'] = client_formal_name
        if response['Status'] == 200:
            log_response(f"ICICI: Logged in!! ({client_formal_name})")
        else:
            log_response(f"ICICI: Login Failed!!")
        return response

    @staticmethod
    def place_order(response, **kwargs):
        userid = kwargs.get('userid', 'Unknown User')
        client_formal_name = kwargs.get('client_formal_name', 'Unknown Client')

        if response.get('Status') == 200 and 'Success' in response:
            order_id = response.get('Success', {}).get('order_id', None)
            log_response(f"ICICI: {userid} Order placed!!")

            response['AppOrderID'] = order_id
            response['type'] = 'success'
            response['ClientName'] = client_formal_name

            print("ICICI: Order placed successfully: ", response)
        else:
            error_msg = response.get('Error', 'unknown_error')
            response['AppOrderID'] = response.get('uniqueorderid', 0)
            response['type'] = error_msg.lower()
            response['message'] = error_msg.lower()

            log_response(f"ICICI {userid} Error: PlaceOrder [{error_msg}]")
            print("ICICI: Order placement failed: ", response)

        return response

    # def __place_order(response, **kwargs):
    #     userid = kwargs.get('userid')
    #     client_formal_name = kwargs.get('client_formal_name')
    #     if 'status' in response and response['status'] == 'SUCCESS':
    #         log_response(f"ICICI: {userid} Order placed!!")
    #         response['AppOrderID'] = response['uniqueorderid']
    #         response['type'] = response['status'].lower()
    #         response['ClientName'] = client_formal_name
    #         return response
    #     else:
    #         response['AppOrderID'] = response.get('uniqueorderid', 0)
    #         response['type'] = response['status'].lower()
    #         log_response(f"ICICI {userid} Error: PlaceOrder [{response['message']}]")
    #         return response

    
    @staticmethod
    def cancel_order(response, **kwargs):
        userid = kwargs.get('order_id')
        return response
    
    @staticmethod
    def margin(response, **kwargs):
        userid = kwargs.get('userid')
        client_formal_name = kwargs.get('client_formal_name')
        if response.get('Status') == 200:
            data = response.get('Success')
            if data:
                margin_dict = {
                    "Bal": str(data.get('total_bank_balance', 0)),
                    "netMarginAvailable": str(data.get('total_bank_balance', 0) - data.get('allocated_equity', 0)),
                    "collateral": str(0),
                    "Broker": "ICICI",
                    "ClientName": client_formal_name
                }
            else:
                margin_dict = {}
        else:
            margin_dict = {'Error': response.get('Error', 'Unknown Error')}
        return {userid: MappingMargin(margin_dict)()}
    
    @staticmethod
    def holdings(self, response, **kwargs):
        userid = kwargs.get('userid')
        client_formal_name = kwargs.get('client_formal_name')
        returning_dict = {}
        if response['Status'] == 200:
            for x in response['Success']:
                scrip_code = self.get_scrip_code(x['stock_code'], x['exchange_code'])
                cdict = {'AuthorizeQuantity': 0,
                         "ClientName": client_formal_name,
                         'Broker': 'ICICI',
                         'ScripName': ManipulationData.SymbolByScripcode(scrip_code),
                         'BuyAvgPrice': x['average_price'],
                         'ClientId': userid,
                         'CollateralQuantity': x['quantity'],
                         'CollateralValuationType': 'NA',
                         'CreatedBy': userid,
                         'CreatedOn': 'NA',
                         'ExchangeBSEInstrumentId': 0,
                         'ExchangeMSEInstrumentId': 0,
                         'ExchangeNSEInstrumentId': str(scrip_code),
                         'market_value': "",
                         'profit_and_loss': x['booked_profit_loss'],
                         'LTP': x['current_market_price'],
                         'Haircut': 0,
                         'HoldingQuantity': x['quantity'],
                         'HoldingType': 2,
                         'ISIN': x['stock_code'],
                         'IsBuyAvgPriceProvided': True if x['average_price'] != 0 else False,
                         'IsCollateralHolding': True if x['quantity'] != 0 else False,
                         'IsNeedToDelete': False if x['quantity'] != 0 else True,
                         'IsPledgeHolding': False if x['quantity'] != 0 else True,
                         'LastUpdatedBy': userid,
                         'LastUpdatedOn': 'NA',
                         'PledgeQuantity': x["quantity"],
                         'RMSHoldingId': 'NA',
                         'UsedQuantity': x["quantity"]}
                returning_dict[x['stock_code']] = cdict
            return {"Holdings": returning_dict}
        else:
            return []

    @staticmethod
    def positions(self, response, **kwargs):
        global scrip_code_, scrip_code
        client_formal_name = kwargs.get('client_formal_name')
        userid = kwargs.get('userid')
        returning_list = []

        if response.get('Status') == 200 and 'Success' in response and response['Success']:
            for x in response['Success']:
                try:                    
                    if x.get("exchange_code") == 'NFO':
                        stock_code = x.get("stock_code", "").strip().upper()
                        expiry_date = x.get("expiry_date", "").strip()
                        right = x.get("right", "").strip().upper()  # Ensure uppercase
                        strike_price = x.get("strike_price", "0")

                        # Convert expiry_date to "27 MAR 2025" format
                        try:
                            expiry_date = datetime.strptime(expiry_date, "%d-%b-%Y").strftime("%d %b %Y").upper()
                        except ValueError:
                            expiry_date = "00 XXX 0000"  # Fallback in case of error

                        # Convert "Put" → "PE", "Call" → "CE"
                        right = "PE" if right == "PUT" else "CE"

                        # Convert strike_price to two decimal places
                        try:
                            strike_price = f"{float(strike_price):.2f}"
                        except ValueError:
                            strike_price = "0.00"

                        # Construct final name_exg
                        name_exg = f"{stock_code} {expiry_date} {right} {strike_price}"
                        sql_exchange_code = f"""select LotSize,scripcode from scripbook where   name like '%{name_exg}%' ;"""
                        
                        with create_engine(f'sqlite:///{BASE_DIR / "db.sqlite3"}').connect() as connection:
                            result = connection.execute(text(sql_exchange_code)).fetchone()

                            lotSize_ = result if result else None
                            # scrip_code_ = result if result else None
                            # cache.set(cache_key, response, timeout=60 * 60)
                            # print("Responselotsize_: ", lotSize_)
                            # print("Responsescrip_code_: ", lotSize_[0])
                        scrip_code = lotSize_[1]
                        scrip_code_ = lotSize_[0]
                        symbol = ManipulationData.SymbolByScripcode(scrip_code)
                        print("symbol", symbol)
                    else:
                        scrip_code = self.get_scrip_code(x.get('stock_code', ''),
                                                         x.get('exchange_code', '')) or 'Unknown'
                        symbol = ManipulationData.SymbolByScripcode(scrip_code)                        
                        
                        sql = f"""select LotSize from scripbook where Scripcode={scrip_code} and name like '%{symbol}%';"""
                        

                        with create_engine(f'sqlite:///{BASE_DIR / "db.sqlite3"}').connect() as connection:
                            result = connection.execute(text(sql)).scalar()

                            scrip_code_ = result if result else None
                            # cache.set(cache_key, response, timeout=60 * 60)                           

                    average_price = float(x.get('average_price', 0))                    
                    # Calculate Unrealized MTM safely
                    lotSize = x.get("lotsize", 0)
                    
                    ltp = float(x.get('ltp', 0))  # Default to 0 if not present

                    order_flow = x.get('action', '').strip()  # Buy or Sell
                    quantity = int(x.get('quantity', 0))  # Total order quantity

                    sell_quantity = int(x.get('quantity', 0)) if x.get('action') == 'Sell' else 0
                    buy_quantity = int(x.get('quantity', 0)) if x.get('action') == 'Buy' else 0
                   
                    # Avoid division by zero
                    buy_avg_price = average_price if buy_quantity > 0 else 0
                    sell_avg_price = average_price if sell_quantity > 0 else 0                    

                    # Calculate MTM and P&L
                    if buy_avg_price >= 0 and sell_avg_price >= 0:
                        if buy_quantity == sell_quantity:
                            realized_mtm = (sell_avg_price - buy_avg_price) * buy_quantity
                            unrealizedMTM = 0
                        elif buy_quantity > 0 and sell_quantity == 0:
                            realized_mtm = 0
                            unrealizedMTM = (buy_quantity * ltp) - (buy_quantity * buy_avg_price)
                        elif buy_quantity == 0 and sell_quantity > 0:
                            realized_mtm = 0
                            unrealizedMTM = (sell_quantity * ltp) - (sell_quantity * sell_avg_price)
                        elif buy_quantity > sell_quantity > 0:
                            realized_mtm = (sell_avg_price - buy_avg_price) * sell_quantity
                            unrealizedMTM = (buy_quantity * ltp) - (buy_quantity * buy_avg_price)
                            # unrealizedMTM = (buy_avg_price - sell_avg_price) * (buy_quantity - sell_quantity)
                        else:  # buy_quantity < sell_quantity
                            realized_mtm = (sell_avg_price - buy_avg_price) * buy_quantity
                            unrealizedMTM = (sell_avg_price - buy_avg_price) * (sell_quantity - buy_quantity)
                    else:
                        realized_mtm = 0
                        unrealizedMTM = 0
                    
                    rdict = {
                        "ClientName": client_formal_name,
                        "AccountID": userid,
                        "TradingSymbol": ManipulationData.SymbolByScripcode(scrip_code),
                        "ExchangeSegment": x.get('exchange_code', ''),
                        "ExchangeInstrumentId": scrip_code,
                        "ProductType": ManipulationData.productType(x.get('product_type', ''), x.get("exchange_code")),
                        "Marketlot": "NA",
                        "Multiplier": "NA",
                        "BuyAveragePrice": str(average_price),
                        "SellAveragePrice": str(average_price),
                        "OpenBuyQuantity": str(buy_quantity),
                        "OpenSellQuantity": str(sell_quantity),
                        "Quantity": str(buy_quantity - sell_quantity),  # Corrected calculation
                        "BuyAmount": str(average_price * buy_quantity),
                        "SellAmount": str(average_price * sell_quantity),
                        "NetAmount": 'NA',
                        "UnrealizedMTM": unrealizedMTM,
                        "RealizedMTM": realized_mtm,
                        "MTM": str(ltp * float(x.get('quantity', 0))),
                        "BEP": "NA",
                        "SumOfTradedQuantityAndPriceBuy": str(buy_quantity * average_price),
                        "SumOfTradedQuantityAndPriceSell": str(sell_quantity * average_price),
                        "StatisticsLevel": "ParentLevel",
                        "IsInterOpPosition": False,
                        "childPositions": {},
                        "MessageCode": 0,
                        "MessageVersion": 1,
                        "TokenID": 0,
                        "ApplicationType": 0,
                        "SequenceNumber": 0,
                        "Broker": "ICICI",
                        "LotSize": scrip_code_
                    }
                    returning_list.append(rdict)
                except Exception as e:
                    log_response(f"ICICI ERROR in netposition: {e}")

            return returning_list
        else:
            log_response(f"ICICI: {userid} get_positions failed!!")
            return []


    # @staticmethod
    # def positions(self, response, **kwargs):
    #     client_formal_name = kwargs.get('client_formal_name')
    #     userid = kwargs.get('userid')
    #     returning_list = []
    #
    #     if response.get('Status') == 200 and 'Success' in response and response['Success']:
    #         for x in response['Success']:
    #             try:
    #                 # Ensure quantity is treated as an integer
    #                 # buy_quantity = int(x['quantity']) if x.get('action') == 'Buy' else 0
    #                 # sell_quantity = int(x['quantity']) if x.get('action') == 'Sell' else 0
    #                 #
    #                 # # Ensure scrip_code retrieval is safe
    #                 # scrip_code = self.get_scrip_code(x.get('stock_code', ''), x.get('exchange_code', '')) or 'Unknown'
    #                 #
    #                 # # Calculate Unrealized MTM safely
    #                 # ltp = float(x.get('ltp', 0))  # Default to 0 if not present
    #                 # average_price = float(x.get('average_price', 0))
    #                 # unrealized_mtm = ltp - average_price
    #
    #                 # Extract quantity values properly from each position
   
    #                 print(f"stock_code: {x.get('stock_code')}, exchange_code: {x.get('exchange_code')} ")
    #                 scrip_code = self.get_scrip_code(x.get('stock_code', ''), x.get('exchange_code', '')) or 'Unknown'
    #                 average_price = float(x.get('average_price', 0))
   
    #                 # Calculate Unrealized MTM safely
    #                
    #                 
    #                 ltp = float(x.get('ltp', 0))  # Default to 0 if not present
    #
    #
    #                 order_flow = x.get('action', '').strip()  # Buy or Sell
    #                 quantity = int(x.get('quantity', 0))  # Total order quantity
    #
    #                 sell_quantity = int(x.get('quantity', 0)) if x.get('action') == 'Sell' else 0
    #                 buy_quantity = int(x.get('quantity', 0)) if x.get('action') == 'Buy' else 0
    #
    #                 print(f"DEBUG: Buy: {buy_quantity}  Sell Quantity: {sell_quantity}, Quantity: {quantity} order_flow: {order_flow}")
    #
    #                 # Avoid division by zero
    #                 buy_avg_price = average_price if buy_quantity > 0 else 0
    #                 sell_avg_price = average_price if sell_quantity > 0 else 0
    #
    
    #                 symbol = ManipulationData.SymbolByScripcode(scrip_code)
    #                 sql = f"""select LotSize from scripbook where Scripcode={scrip_code} and name like '%{symbol}%';"""
    #                
    #
    #                 with create_engine(f'sqlite:///{BASE_DIR / "db.sqlite3"}').connect() as connection:
    #                     result = connection.execute(text(sql)).scalar()
    #
    #                     scrip_code_ = result if result else None
    #                     # cache.set(cache_key, response, timeout=60 * 60)
    #
    #                 # Calculate MTM and P&L
    #                 if buy_avg_price >= 0 and sell_avg_price >= 0:
    #                     if buy_quantity == sell_quantity:
    #                         realized_mtm = (sell_avg_price - buy_avg_price) * buy_quantity
    #                         unrealizedMTM = 0
    #                     elif buy_quantity > 0 and sell_quantity == 0:
    #                         realized_mtm = 0
    #                         unrealizedMTM = (buy_quantity * ltp) - (buy_quantity * buy_avg_price)
    #                     elif buy_quantity == 0 and sell_quantity > 0:
    #                         realized_mtm = 0
    #                         unrealizedMTM = (sell_quantity * ltp) - (sell_quantity * sell_avg_price)
    #                     elif buy_quantity > sell_quantity > 0:
    #                         realized_mtm = (sell_avg_price - buy_avg_price) * sell_quantity
    #                         unrealizedMTM = (buy_quantity * ltp) - (buy_quantity * buy_avg_price)
    #                         # unrealizedMTM = (buy_avg_price - sell_avg_price) * (buy_quantity - sell_quantity)
    #                     else:  # buy_quantity < sell_quantity
    #                         realized_mtm = (sell_avg_price - buy_avg_price) * buy_quantity
    #                         unrealizedMTM = (sell_avg_price - buy_avg_price) * (sell_quantity - buy_quantity)
    #                 else:
    #                     realized_mtm = 0
    #                     unrealizedMTM = 0
    #
    #                 rdict = {
    #                     "ClientName": client_formal_name,
    #                     "AccountID": userid,
    #                     "TradingSymbol": ManipulationData.SymbolByScripcode(scrip_code),
    #                     "ExchangeSegment": x.get('exchange_code', ''),
    #                     "ExchangeInstrumentId": scrip_code,
    #                     "ProductType": ManipulationData.productType(x.get('product_type', '')),
    #                     "Marketlot": "NA",
    #                     "Multiplier": "NA",
    #                     "BuyAveragePrice": str(average_price),
    #                     "SellAveragePrice": str(average_price),
    #                     "OpenBuyQuantity": str(buy_quantity),
    #                     "OpenSellQuantity": str(sell_quantity),
    #                     "Quantity": str(buy_quantity - sell_quantity),  # Corrected calculation
    #                     "BuyAmount": str(average_price * buy_quantity),
    #                     "SellAmount": str(average_price * sell_quantity),
    #                     "NetAmount": 'NA',
    #                     "UnrealizedMTM": unrealizedMTM,
    #                     "RealizedMTM": realized_mtm,
    #                     "MTM": str(ltp * float(x.get('quantity', 0))),
    #                     "BEP": "NA",
    #                     "SumOfTradedQuantityAndPriceBuy": str(buy_quantity * average_price),
    #                     "SumOfTradedQuantityAndPriceSell": str(sell_quantity * average_price),
    #                     "StatisticsLevel": "ParentLevel",
    #                     "IsInterOpPosition": False,
    #                     "childPositions": {},
    #                     "MessageCode": 0,
    #                     "MessageVersion": 1,
    #                     "TokenID": 0,
    #                     "ApplicationType": 0,
    #                     "SequenceNumber": 0,
    #                     "Broker": "ICICI",
    #                     "LotSize": scrip_code_
    #                 }
    #                 returning_list.append(rdict)
    #             except Exception as e:
    #                 log_response(f"ICICI ERROR in netposition: {e}")
    #
    #         return returning_list
    #     else:
    #         log_response(f"ICICI: {userid} get_positions failed!!")
    #         return []

    # @staticmethod
    # def positions(self, response, **kwargs):
    #     client_formal_name = kwargs.get('client_formal_name')
    #     userid = kwargs.get('userid')
    #     returning_list = []
    #     if 'Success' in response and response['Status'] == 200 and response['Success'] is not None:
    #         for x in response['Success']:
    #             buy_quantity = x['quantity'] if x['action'] == 'Buy' else '0'
    #             sell_quantity = x['quantity'] if x['action'] == 'Sell' else '0'
    #             scrip_code = self.get_scrip_code(x['stock_code'], x['exchange_code'])
    #             rdict = {
    #                 "ClientName": client_formal_name,
    #                 "AccountID": userid,
    #                 "TradingSymbol": ManipulationData.SymbolByScripcode(scrip_code),
    #                 "ExchangeSegment": x['exchange_code'],
    #                 "ExchangeInstrumentId": scrip_code,
    #                 "ProductType": ManipulationData.productType(x['product_type']),
    #                 "Marketlot": "NA",
    #                 "Multiplier": "NA",
    #                 "BuyAveragePrice": x['average_price'],
    #                 "SellAveragePrice": x['average_price'],
    #                 "OpenBuyQuantity": buy_quantity,
    #                 "OpenSellQuantity": sell_quantity,
    #                 "Quantity": x["quantity"],
    #                 "BuyAmount": x['average_price'],
    #                 "SellAmount": str(x['average_price']),
    #                 "NetAmount": 'NA',
    #                 "UnrealizedMTM": f"{float(x['ltp']) - float(x['average_price']):.2f}",
    #                 # "RealizedMTM": str(round(x['buyamount'] - x['sellamount'],2)),
    #                 "RealizedMTM": x['pnl'],
    #                 "MTM": str(float(x['ltp']) * float(x['quantity'])),
    #                 "BEP": "NA",
    #                 "SumOfTradedQuantityAndPriceBuy": str(x['quantity']),
    #                 "SumOfTradedQuantityAndPriceSell": str(x['quantity']),
    #                 "StatisticsLevel": "ParentLevel",
    #                 "IsInterOpPosition": False,
    #                 "childPositions": {},
    #                 "MessageCode": 0,
    #                 "MessageVersion": 1,
    #                 "TokenID": 0,
    #                 "ApplicationType": 0,
    #                 "SequenceNumber": 0,
    #                 "Broker": "ICICI"
    #             }
    #             returning_list.append(rdict)
    #         return returning_list
    #     else:
    #         log_response(f"ICICI: {userid} get_positions failed!!")
    #         return []


    # def positions(self, response, **kwargs):
    #     client_formal_name = kwargs.get('client_formal_name')
    #     userid = kwargs.get('userid')
    #     returning_list = []
    #     if 'Success' in response and response['Status'] == 200 and response['Success'] is not None:
    #         for x in response['Success']:
    #             try:
    #                 buy_quantity = x['quantity'] if x['action'] == 'Buy' else '0'
    #                 sell_quantity = x['quantity'] if x['action'] == 'Sell' else '0'
    #                 scrip_code = self.get_scrip_code(x['stock_code'], x['exchange_code'])
    #                 rdict = {
    #                     "ClientName": client_formal_name,
    #                     "AccountID": userid,
    #                     "TradingSymbol": ManipulationData.SymbolByScripcode(scrip_code),
    #                     "ExchangeSegment": x['exchange_code'],
    #                     "ExchangeInstrumentId": scrip_code,
    #                     "ProductType": ManipulationData.productType(x['product_type']),
    #                     "Marketlot": "NA",
    #                     "Multiplier": "NA",
    #                     "BuyAveragePrice": x['average_price'],
    #                     "SellAveragePrice": x['average_price'],
    #                     "OpenBuyQuantity": buy_quantity,
    #                     "OpenSellQuantity": sell_quantity,
    #                     "Quantity": float(buy_quantity - sell_quantity),
    #                     "BuyAmount": x['average_price'],
    #                     "SellAmount": str(x['average_price']),
    #                     "NetAmount": 'NA',
    #                     "UnrealizedMTM": f"{float(x['ltp']) - float(x['average_price']):.2f}",
    #                     # "RealizedMTM": str(round(x['buyamount'] - x['sellamount'],2)),
    #                     "RealizedMTM": x['pnl'],
    #                     "MTM": str(float(x['ltp']) * float(x['quantity'])),
    #                     "BEP": "NA",
    #                     "SumOfTradedQuantityAndPriceBuy": str(x['quantity']),
    #                     "SumOfTradedQuantityAndPriceSell": str(x['quantity']),
    #                     "StatisticsLevel": "ParentLevel",
    #                     "IsInterOpPosition": False,
    #                     "childPositions": {},
    #                     "MessageCode": 0,
    #                     "MessageVersion": 1,
    #                     "TokenID": 0,
    #                     "ApplicationType": 0,
    #                     "SequenceNumber": 0,
    #                     "Broker": "ICICI"
    #                 }
    #                 returning_list.append(rdict)
    #             except Exception as e:
    #                 log_response(f"ICICI ERROR in netposition: {e}")
    #
    #         return returning_list
    #     else:
    #         log_response(f"ICICI: {userid} get_positions failed!!")
    #         return []
        
    @staticmethod
    def orderbook(response, **kwargs):
        userid = kwargs.get('userid')
        client_formal_name = kwargs.get('client_formal_name')
        try:

            # data1 = response1['Success'] if response1['Status'] == 200 else None
            # returning_response = [MappingOrderBook(mos | {"Broker": "ICICI", "ClientName": client_formal_name, "ClientID": userid, "action":mos["action"].upper()})() for
            #                       mos in data1] if data1 is not None else []
            
            # data2 = response2['Success'] if response2['Status'] == 200 else None
            # returning_response1 = [MappingOrderBook(mos | {"Broker": "ICICI", "ClientName": client_formal_name, "ClientID": userid, "action":mos["action"].upper()})() for
            #                       mos in data2] if data2 is not None else []
            
            data = response['Success'] if response['Status'] == 200 else None
            orders = [MappingOrderBook(mos | {"Broker": "ICICI", "ClientName": client_formal_name, "ClientID": userid, "action":mos["action"].upper()})() for
                                  mos in data] if data is not None else []
            return orders
        except Exception as e:
            log_response(f"ICICI Client Error: OrderBook Error in client {userid}")
            log_response(f"ICICI ERROR: {e} RESPONSE: {response} {response}")
            return []
    
    @staticmethod
    def tradebook(response, **kwargs):
        """Processes tradebook response from ICICI Breeze API into a structured format."""
        
        userid = kwargs.get('userid')
        client_formal_name = kwargs.get('client_formal_name')

        try:
            if not isinstance(response, dict):
                raise ValueError("Invalid response format: Expected a dictionary")
            data = []

            if response.get('Status') == 200 and response.get('Success'):
                for x in response['Success']:
                    tdict = {
                        "Broker": "ICICI",
                        "TradingSymbol": x.get("stock_code", ""),
                        "ClientName": client_formal_name,
                        "LoginID": x.get("client_id", ""),
                        "ClientID": x.get("client_id", ""),
                        "AppOrderID": x.get("order_id", ""),
                        "OrderReferenceID": "",
                        "GeneratedBy": client_formal_name,
                        "ExchangeOrderID": str(x.get("order_id", "")),
                        "OrderCategoryType": x.get("order_type", ""),
                        "ExchangeSegment": x.get("exchange_code", ""),
                        "ExchangeInstrumentID": (
                            ManipulationData.ScripcodeBySymbol(x.get("stock_code", ""), x.get("exchange_code", ""))
                            or x.get("stock_code", "")
                        ),
                        "OrderSide": x.get("action", "").upper(),
                        "OrderType": x.get("order_type", ""),
                        "ProductType": x.get("order_type", ""),
                        "TimeInForce": "NA",
                        "OrderPrice": float(x.get("average_cost", 0.0)),
                        "OrderQuantity": int(x.get("quantity", 0)),
                        "OrderStopPrice": "NA",
                        "OrderStatus": "NA",
                        "OrderAverageTradedPrice": float(x.get("average_cost", 0.0)),
                        "LeavesQuantity": "NA",
                        "CumulativeQuantity": int(x.get("quantity", 0)),
                        "OrderDisclosedQuantity": 0,
                        "OrderGeneratedDateTime": "NA",
                        "ExchangeTransactTime": x.get("average_cost", ""),
                        "LastUpdateDateTime": x.get("average_cost", ""),
                        "OrderUniqueIdentifier": str(x.get("order_id", "")),
                        "OrderLegStatus": "SingleOrderLeg",
                        "LastTradedPrice": float(x.get("average_cost", 0.0)),
                        "LastTradedQuantity": int(x.get("quantity", 0)),
                        "LastExecutionTransactTime": x.get("average_cost", ""),
                        "ExecutionID": x.get("dp_id", ""),
                        "ExecutionReportIndex": "NA",
                        "IsSpread": False,
                        "MessageCode": "NA",
                        "MessageVersion": "NA",
                        "TokenID": "NA",
                        "ApplicationType": "NA",
                        "SequenceNumber": "NA",
                    }
                    data.append(tdict)

            return data

        except Exception as e:
            #log_response(f"ICICI Client Error: TradeBook Error in client {userid}")
            log_response(f"ICICI ERROR: {e}")
            return []


class ManipulationData():    
    def ScripcodeBySymbol(strategy_name:str, exchange:str)->int:
        """
        Returns the corresponding scripcode for the given input strategy_name.
            'TATAPOWER' -> 500400
        """
        response = []
        cache_key = f"scripcode_{strategy_name}_{exchange}"
        if response is not None:
            return response
        exchange:str = exchange[0].upper()
        query = f"""
            SELECT Scripcode FROM scripbook 
            WHERE name = '{strategy_name}' AND Exch = '{exchange}';
        """
        with create_engine(f'sqlite:///{BASE_DIR / "db.sqlite3"}').connect() as connection:
            result = connection.execute(text(query)).scalar()
            
            response = result if result else None
            cache.set(cache_key, response, timeout=60*60)
        return response
    
    @staticmethod
    def SymbolByScripcode(scripcode: int) -> str:
        """
        Returns the corresponding symbol for the given scripcode.
            500400 -> 'TATAPOWER'
        """
        cache_key = f"symbol_{scripcode}"
        response = cache.get(cache_key)
        if response is not None:
            return response
        query = f"""
            SELECT name FROM scripbook 
            WHERE Scripcode = {scripcode};
        """
        with create_engine(f'sqlite:///{BASE_DIR / "db.sqlite3"}').connect() as connection:
            result = connection.execute(text(query)).scalar()
            
            response = result if result else None
            cache.set(cache_key, response, timeout=60*60)
        return response
    
    @staticmethod
    def productType(product:str, exchange_code)->str:        
        if exchange_code == 'NFO':
            if product in ['Cash', 'cash', 'CASH', 'optionplus']:
                return 'INTRADAY'
            elif product in ['margin', 'Margin', 'MARGIN', 'Options']:
                return 'DELIVERY'
            else:
                return product
        else:
            if product in ['Cash', 'cash', 'CASH']:
                return 'DELIVERY'
            elif product in ['margin', 'Margin', 'MARGIN', 'Options']:
                return 'INTRADAY'
            # elif product in ["Options"]:
            #     return 'MIS'
            else:
                return product
# nse,bse->equty->'INTRADAY':'margin'->
    # nfo,bfo,mcx->fno->'DELIVERY':'cash'-> option -> NIFTY 06 MAR 2025 CE 23250.00->INTRADAY->optionpluse
    #                                                                         DELIVERY->options
    #                                     future -> NIFTY expiry_date ->INTRADAY->futurepluse
    #                                                                         DELIVERY->futures
