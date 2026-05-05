# import json
# import threading
# import time
#
# import requests
# import base64
# from datetime import datetime, timedelta
# from hashlib import sha256
# import csv
# from io import BytesIO
# from zipfile import ZipFile
# from urllib.request import urlopen
# from urllib.parse import quote_plus
# import pandas as pd
# import os
# import sys
# import logging
# from .icicinew import OTP
# import pyotp
#
# dirs = os.path.dirname(os.path.abspath(__file__))
#
# sys.path.insert(1, dirs)
# import Brokers.ICICIapis.configs as configs
#
# # from icicilogin import OTP
#
# requests.packages.urllib3.util.connection.HAS_IPV6 = False
#
# # resp = urlopen(configs.SECURITY_MASTER_URL)
# # zipfile = ZipFile(BytesIO(resp.read()))
# api_endpoint = configs.APIEndPoint
# resp_message = configs.ResponseMessage
# except_message = configs.ExceptionMessage
# req_type = configs.APIRequestType
# logger = logging.getLogger('engineio.client')
# logger.propagate = False
# logger.setLevel(logging.CRITICAL)
# from .transformer import FromICICI, ToICICI
#
#
# class ICICIConnect():
#     def __init__(self, apiKey=None, secretKey=None, client_code=None,
#                  phoneNumber=None, password=None, email=None, totp=None, **kwargs):
#         self.user_id = None
#         self.api_key = apiKey
#         self.session_key = None
#         self.api_session = None  # apisession
#         self.secret_key = secretKey
#         self.session_token = None
#         self._totp = totp
#         self._el_time = None
#         self.sio_rate_refresh_handler = None
#         self.sio_order_refresh_handler = None
#         self.sio_ohlcv_stream_handler = None
#         self.api_handler = None
#         self.loginId = email
#         self.client_code = client_code
#         self.phoneNumber = phoneNumber
#         self.password = password
#         self.Broker = "ICICI"
#         self.client_name = None
#         self.on_ticks = None
#         self.on_ticks2 = None  # for strategy algo, not to expose to users
#         self.stock_script_dict_list = []
#         self.token_script_dict_list = []
#         self.tux_to_user_value = configs.TUX_TO_USER_MAP
#         self.orderconnect = 0
#         self.from_date = (datetime.now() - timedelta(days=0)).isoformat().split("T")[0]
#         self.to_date = datetime.now().isoformat().split("T")[0]
#
#     def get_stock_script_list(self):
#         try:
#             self.stock_script_dict_list = [{}, {}, {}, {}, {}]
#             self.token_script_dict_list = [{}, {}, {}, {}, {}]
#             with requests.Session() as s:
#                 download = s.get(configs.STOCK_SCRIPT_CSV_URL)
#                 # print("download", download)
#
#                 decoded_content = download.content.decode('utf-8')
#
#                 cr = csv.reader(decoded_content.splitlines(), delimiter=',')
#                 # print("decoded_csv", cr)
#                 my_list = list(cr)
#                 # print("my_list", my_list)
#                 for row in my_list:
#                     # print("row:", row)
#                     if row[2] == "BSE":
#                         self.stock_script_dict_list[0][row[3]] = row[5]
#                         self.token_script_dict_list[0][row[5]] = [row[3], row[1]]
#                     elif row[2] == "NSE":
#                         self.stock_script_dict_list[1][row[3]] = row[5]
#                         self.token_script_dict_list[1][row[5]] = [row[3], row[1]]
#                     elif row[2] == "NDX":
#                         self.stock_script_dict_list[2][row[7]] = row[5]
#                         self.token_script_dict_list[2][row[5]] = [row[7], row[1]]
#                     elif row[2] == "MCX":
#                         self.stock_script_dict_list[3][row[7]] = row[5]
#                         self.token_script_dict_list[3][row[5]] = [row[7], row[1]]
#                     elif row[2] == "NFO":
#                         # print("row_nfo")
#                         self.stock_script_dict_list[4][row[7]] = row[5]
#                         self.token_script_dict_list[4][row[5]] = [row[7], row[1]]
#         except Exception as e:
#             print("EXception", e)
#
#     def get_stock_code(self, scrip_code):
#         for market_dict in self.token_script_dict_list:
#             if scrip_code in market_dict:
#                 return market_dict[scrip_code][0]
#         return None
#
#     def get_scrip_code(self, stock_code, exchange_code):
#
#         exchange_index = {
#             "BSE": 0,
#             "NSE": 1,
#             "NDX": 2,
#             "MCX": 3,
#             "NFO": 4
#         }.get(exchange_code.upper())
#         print(f" stock_code: {stock_code} and exchange_code: {exchange_code}")
#         if not stock_code or not exchange_code:
#             print(f"ERROR: Missing stock_code: {stock_code} or exchange_code: {exchange_code}")
#             return None
#         if exchange_index is not None:
#             market_dict = self.stock_script_dict_list[exchange_index]
#             # print(f"market_dict :{market_dict}")
#             print("qwqewqe", market_dict.get(stock_code, None))
#             return market_dict.get(stock_code, None)
#         return None
#
#     def api_util(self):
#         try:
#             headers = {
#                 "Content-Type": "application/json"
#             }
#             body = {
#                 "SessionToken": self.session_key,
#                 "AppKey": self.api_key
#             }
#             body = json.dumps(body, separators=(',', ':'))
#             url = configs.API_URL + api_endpoint.CUST_DETAILS.value
#             response = requests.get(url=url, data=body, headers=headers)
#             self._el_time = response.elapsed.total_seconds()
#             json_data = response.json()
#
#             if 'Success' in json_data and json_data['Success'] is not None:
#                 base64_session_token = json_data['Success']['session_token']
#                 self.session_token = base64_session_token
#                 result = base64.b64decode(base64_session_token.encode('ascii')).decode('ascii')
#                 self.client_name = json_data['Success']['idirect_user_name']
#                 self.user_id = result.split(":")[0]
#                 self.session_key = result.split(":")[1]
#                 return {
#                     "Status": 200,
#                     "session_key": self.session_key
#                 }
#             elif 'Status' in json_data and 'Error' in json_data and json_data['Status'] != 200:
#                 if json_data['Error'] == 'Invalid session.':
#                     raise Exception(except_message.SESSIONKEY_INCORRECT.value)
#                 elif json_data['Error'] == 'Public Key does not exist.':
#                     raise Exception(except_message.APPKEY_INCORRECT.value)
#                 elif json_data['Error'] == 'Resource not available.':
#                     raise Exception(except_message.SESSIONKEY_EXPIRED.value)
#                 else:
#                     raise Exception(except_message.CUSTOMERDETAILS_API_EXCEPTION.value)
#             else:
#                 raise Exception("Unexpected format in API response")
#         except json.decoder.JSONDecodeError:
#             raise Exception("Invalid JSON format in API response")
#         except KeyError as e:
#             raise Exception(f"KeyError: {e} not found in API response")
#         except Exception as e:
#             raise Exception(f"Unexpected error: {str(e)}")
#
#     def client_login(self, **kwargs):
#         from Brokers.ICICIapis.icici_session_key import session_automate1
#         import urllib
#         url = "https://api.icicidirect.com/apiuser/login?api_key="
#         new_url = url + quote_plus(self.api_key)
#         apisession = session_automate1(new_url, self.loginId, self.password, self._totp)
#         self.api_session = apisession
#         resp = self.generate_session(self.secret_key, apisession)
#         # return FromICICI.login(resp, userid=self.user_id, client_formal_name=self.client_name)
#         return FromICICI.login(resp, userid=self.user_id, client_formal_name=self.client_name or "Unknown Client")
#
#     def generate_session(self, api_secret, session_token):
#         self.session_key = session_token
#         self.secret_key = api_secret
#         login_resp = self.api_util()
#         self.get_stock_script_list()
#         self.api_handler = ApificationBreeze(self)
#         return login_resp
#
#     def get_customer_details(self, api_session=""):
#         if self.api_handler:
#             return self.api_handler.get_customer_details(api_session)
#
#     def get_holding1(self, **args):
#         if self.api_handler:
#             print(self.api_handler.get_demat_holdings())
#
#     def get_balance(self, clientID):
#         if self.api_handler:
#             fundsResponse = self.api_handler.get_funds()
#             return FromICICI.margin(fundsResponse, userid=self.client_code, client_formal_name=self.client_name)
#
#     def checkStatus(self, clientID=None, **kwargs):
#         """
#         Check if the user is logged in to the system for ICICI API.
#         return: True if the user is logged in, False otherwise.
#         """
#         try:
#             if clientID is None:
#                 raise ValueError("clientID is required")
#
#             if not self.api_handler:
#                 raise RuntimeError("API handler is not initialized")
#             fundsResponse = self.api_handler.get_funds()
#             if fundsResponse['Status'] == 200 and 'Success' in fundsResponse:
#                 data = fundsResponse['Success']
#                 if data:
#                     return True
#
#             return False
#         except Exception as e:
#             return False
#
#     def set_funds(self, transaction_type="", amount="", segment=""):
#         if self.api_handler:
#             return self.api_handler.set_funds(transaction_type, amount, segment)
#
#     def get_historical_data(self, interval="", from_date="", to_date="", stock_code="", exchange_code="",
#                             product_type="", expiry_date="", right="", strike_price=""):
#         if self.api_handler:
#             return self.api_handler.get_historical_data(interval, from_date, to_date, stock_code, exchange_code,
#                                                         product_type, expiry_date, right, strike_price)
#
#     def get_historical_data_v2(self, interval="", from_date="", to_date="", stock_code="", exchange_code="",
#                                product_type="", expiry_date="", right="", strike_price=""):
#         if self.api_handler:
#             return self.api_handler.get_historical_data_v2(interval, from_date, to_date, stock_code, exchange_code,
#                                                            product_type, expiry_date, right, strike_price)
#
#     def add_margin(self, product_type="", stock_code="", exchange_code="", settlement_id="", add_amount="",
#                    margin_amount="", open_quantity="", cover_quantity="", category_index_per_stock="", expiry_date="",
#                    right="", contract_tag="", strike_price="", segment_code=""):
#         if self.api_handler:
#             return self.api_handler.add_margin(product_type, stock_code, exchange_code, settlement_id, add_amount,
#                                                margin_amount, open_quantity, cover_quantity, category_index_per_stock,
#                                                expiry_date, right, contract_tag, strike_price, segment_code)
#
#     def get_margin(self, exchange_code=""):
#         if self.api_handler:
#             return self.api_handler.get_margin(exchange_code)
#
#     def place_order(self, symbol, exchangeSegment, product, orderSide, orderType, productType, limitPrice, stopPrice,
#                     orderQuantity, price="", validity_date="", disclosed_quantity="", expiry_date="", right="",
#                     strike_price="", user_remark="", order_type_fresh="", order_rate_fresh="", settlement_id="",
#                     order_segment_code="", lot_size="", **kwargs):
#         if self.api_handler:
#             stock_code = kwargs.get('exchangeInstrumentID')
#             stock_code_val = symbol
#             print("stock_code_val", stock_code_val)
#             exchange = ToICICI.exchange(exchangeSegment)
#             print("Exchange_244", exchange)
#             validity = ToICICI.IntraOrNrml(productType)
#             print("Validity_246", validity)
#             product_actual = ToICICI.productType(productType, exchange, expiry_date)
#             print("Product_actual_248", product_actual)
#             orderResp = self.api_handler.place_order(stock_code=stock_code_val, exchange_code=exchange,
#                                                      product=product_actual, action=orderSide.lower(),
#                                                      order_type=orderType, stoploss=str(stopPrice),
#                                                      quantity=str(orderQuantity), price=float(limitPrice),
#                                                      validity=validity, validity_date=validity_date,
#                                                      disclosed_quantity=disclosed_quantity, expiry_date=expiry_date,
#                                                      right=right, strike_price=strike_price, user_remark=user_remark,
#                                                      order_type_fresh=order_type_fresh,
#                                                      order_rate_fresh=order_rate_fresh, settlement_id=settlement_id,
#                                                      order_segment_code=order_segment_code, lot_size=lot_size)
#             print("orderResp_250", orderResp)
#             return FromICICI.place_order(orderResp, userid=self.user_id, client_formal_name=self.client_name)
#
#     def square_off(self, symbol, exchangeSegment, product, orderSide, orderType, productType, limitPrice, stopPrice,
#                    orderQuantity, price="", validity_date="", disclosed_quantity="", expiry_date="", right="",
#                    strike_price="", user_remark="", order_type_fresh="", order_rate_fresh="", settlement_id="",
#                    order_segment_code="", **kwargs):
#         if self.api_handler:
#             print("Square off", productType)
#             stock_code = kwargs.get('exchangeInstrumentID')
#             print("Stock code", stock_code)
#             stock_code_val = self.get_stock_code(str(stock_code))
#             print("Stock code val", stock_code_val)
#             exchange = ToICICI.exchange(exchangeSegment)
#             print("Exchange", exchange)
#             validity = ToICICI.IntraOrNrml(productType)
#             print("Validity", validity)
#             product_actual = ToICICI.productType(productType, exchange)
#             print("Product actual", product_actual)
#             orderResp = self.api_handler.place_order(stock_code=stock_code_val, exchange_code=exchange,
#                                                      product=product_actual, action=orderSide.lower(),
#                                                      order_type=orderType, stoploss=str(stopPrice),
#                                                      quantity=str(orderQuantity), price=float(limitPrice),
#                                                      validity=validity, validity_date=validity_date,
#                                                      disclosed_quantity=disclosed_quantity, expiry_date=expiry_date,
#                                                      right=right, strike_price=strike_price, user_remark=user_remark,
#                                                      order_type_fresh=order_type_fresh,
#                                                      order_rate_fresh=order_rate_fresh, settlement_id=settlement_id,
#                                                      order_segment_code=order_segment_code)
#             print("orderResp", orderResp)
#             return FromICICI.place_order(orderResp, userid=self.user_id, client_formal_name=self.client_name)
#
#     def get_order_detail(self, exchange_code="", order_id=""):
#         if self.api_handler:
#             return self.api_handler.get_order_detail(exchange_code, order_id)
#
#     # def order_book(self, **kwargs):
#     #     if self.api_handler:
#     #         exchanges = ["NSE", "BSE", "NFO", "BFO","MCX"]
#     #         all_orders = []
#     #         for exchange in exchanges:
#     #             orders = self.api_handler.get_order_list(exchange,self.from_date, self.to_date)
#     #             resp = FromICICI.orderbook(orders ,userid=self.client_code, client_formal_name=self.client_name)
#     #             all_orders.extend(resp)
#     #         return all_orders
#
#     def order_book(self, **kwargs):
#         if not self.api_handler:
#             print("Error: API handler is not initialized.")
#             return []
#
#         exchanges = ["NSE", "BSE", "NFO", "BFO", "MCX"]
#         all_orders = []
#
#         for exchange in exchanges:
#             try:
#                 orders = self.api_handler.get_order_list(exchange, self.from_date, self.to_date)
#                 if not orders:
#                     print(f"Warning: No orders found for {exchange}")
#                     continue
#
#                 resp = FromICICI.orderbook(orders, userid=self.client_code, client_formal_name=self.client_name)
#
#                 if isinstance(resp, list):
#                     all_orders.extend(resp)
#                 else:
#                     print(f"Unexpected response type from orderbook for {exchange}: {type(resp)}")
#
#             except Exception as e:
#                 print(f"Error fetching orders for {exchange}: {e}")
#
#         return all_orders
#
#     def cancel_order(self, **kwargs):
#         orderUniqueIdentifier = kwargs.get('orderUniqueIdentifier', None)
#         exchange = kwargs.get('exchange', None)
#         if self.api_handler:
#             cancel_resp = self.api_handler.cancel_order(exchange, orderUniqueIdentifier)
#             print(cancel_resp)
#             return FromICICI.cancel_order(cancel_resp, userid=self.user_id, client_formal_name=self.client_name)
#
#     def modify_order(self, appOrderID,
#                      traded_exchange,
#                      modifiedOrderType,
#                      modifiedOrderQuantity,
#                      modifiedLimitPrice,
#                      modifiedDisclosedQuantity,
#                      modifiedStopPrice,
#                      validity="",
#                      validity_date="", **kwarg):
#         if self.api_handler:
#             exchange = ToICICI.exchange(traded_exchange)
#             return self.api_handler.modify_order(order_id=appOrderID, exchange_code=exchange,
#                                                  order_type=modifiedOrderType, stoploss=modifiedStopPrice,
#                                                  quantity=modifiedOrderQuantity,
#                                                  price=modifiedLimitPrice, validity=validity, disclosed_quantity='',
#                                                  validity_date=validity_date)
#
#     def get_holding(self, clientID, **kwargs):
#         if self.api_handler:
#             exchange_code = "NSE"
#             stock_code = ""
#             portfolio_type = ""
#             resp = self.api_handler.get_portfolio_holdings(exchange_code, self.from_date, self.to_date, stock_code,
#                                                            portfolio_type)
#             return FromICICI.holdings(self, resp, userid=self.client_code, client_formal_name=self.client_name)
#
#     def get_position_netwise(self, clientID, **kwargs):
#         if self.api_handler:
#             net_resp = self.api_handler.get_portfolio_positions()
#             print("Net resp", net_resp)
#             return FromICICI.positions(self, net_resp, userid=self.client_code, client_formal_name=self.client_name)
#
#     def get_portfolio_positions(self):
#         if self.api_handler:
#             return self.api_handler.get_portfolio_positions()
#
#     def get_quotes(self, stock_code="", exchange_code="", expiry_date="", product_type="", right="", strike_price=""):
#         if self.api_handler:
#             return self.api_handler.get_quotes(stock_code, exchange_code, expiry_date, product_type, right,
#                                                strike_price)
#
#     def get_option_chain_quotes(self, stock_code="", exchange_code="", expiry_date="", product_type="", right="",
#                                 strike_price=""):
#         if (self.api_handler):
#             return self.api_handler.get_option_chain_quotes(stock_code, exchange_code, expiry_date, product_type, right,
#                                                             strike_price)
#
#     def square_off1(self, source_flag="", stock_code="", exchange_code="", quantity="", price="", action="",
#                     order_type="", validity="", stoploss="", disclosed_quantity="", protection_percentage="",
#                     settlement_id="", margin_amount="", open_quantity="", cover_quantity="", product="", expiry_date="",
#                     right="", strike_price="", validity_date="", trade_password="", alias_name="", order_reference="",
#                     position_exchange_code=""):
#         if self.api_handler:
#             return self.api_handler.square_off(source_flag, stock_code, exchange_code, quantity, price, action,
#                                                order_type, validity, stoploss, disclosed_quantity,
#                                                protection_percentage, settlement_id, margin_amount, open_quantity,
#                                                cover_quantity, product, expiry_date, right, strike_price, validity_date,
#                                                trade_password, alias_name, order_reference, position_exchange_code)
#
#     def get_trade(self, **kwargs):
#         if self.api_handler:
#             exchanges = ["NSE", "BSE", "NFO", "BFO", "MCX"]
#             all_trades = []
#             for exchange in exchanges:
#                 trades = self.api_handler.get_trade_list(self.from_date, self.to_date, exchange, product_type="",
#                                                          action="", stock_code="")
#                 resp = FromICICI.tradebook(trades, userid=self.user_id, client_formal_name=self.user_id)
#                 all_trades.extend(resp)
#             return all_trades
#             # exchange_code = 'NSE'
#             # trade_resp = self.api_handler.get_trade_list(self.from_date, self.to_date, exchange_code, product_type = "", action = "", stock_code= "")
#             # return FromICICI.tradebook(trade_resp, userid=self.user_id, client_formal_name=self.user_id)
#
#     def margin_Utilized(self, **kwargs):
#         used_percentage = kwargs.get('Percentage', None)
#         ltp = kwargs.get('ltp', None)
#         try:
#             margin = self.get_balance(self.client_code)
#             if isinstance(margin, dict) and len(margin) > 0:
#                 client_data = next(iter(margin.values()))
#                 available_balance = client_data.get('cashAvailable', None)
#                 invested_price = client_data.get('marginUtilized', None)
#
#         except:
#             available_balance = 'NA'
#             invested_price = 'NA'
#
#         """
#         invested_price_sum = 0
#         try:
#             exchange_code = 'NSE'
#             holdings = self.api_handler.get_trade_list(self.from_date, self.to_date, exchange_code, product_type = "", action = "", stock_code= "")
#             if holdings['Status'] == 200 and holdings['Success'] is not None:
#                 invested_price_sum += sum(float(item['dpquantity']) * float(item['buyavgprice']) for item in holdings['Success'])
#         except Exception as e:
#             print(str(e))
#             invested_price_sum = 'NA'
#
#         """
#
#         return {
#             'broker': self.Broker,
#             'client_code': self.client_code,
#             'client_formal_name': self.client_name,
#             'invested_price_sum': invested_price,
#             'available_balance': available_balance,
#             'ltp': ltp,
#             'shares_qty': self.calculate_quantity(available_balance, ltp),
#             'shares_qty_with_invested': self.calculate_quantity_with_invested(available_balance, invested_price,
#                                                                               used_percentage, ltp),
#         }
#
#     def calculate_quantity(self, avlb_balance, stock_price):
#         try:
#             import math
#             avlb_balance = float(avlb_balance)
#             stock_price = float(stock_price)
#             quantity = avlb_balance / stock_price
#             rounded_quantity = math.floor(quantity) if quantity >= 1 else 0
#             return rounded_quantity
#         except:
#             return 'NA'
#
#     def calculate_quantity_with_invested(self, avlb_balance, invested_price_sum, used_percentage, stock_price):
#         try:
#             import math
#             avlb_balance = float(avlb_balance) + float(invested_price_sum)
#             used_percentage = float(used_percentage)
#             stock_price = float(stock_price)
#             used_amount = avlb_balance * (used_percentage / 100)
#             quantity = used_amount / stock_price
#             rounded_quantity = math.floor(quantity)
#             return rounded_quantity
#         except:
#             return 'NA'
#
#     def get_trade_detail(self, exchange_code="", order_id=""):
#         if self.api_handler:
#             return self.api_handler.get_trade_detail(exchange_code, order_id)
#
#     def get_names(self, exchange_code="", stock_code=""):
#         if self.api_handler:
#             return self.api_handler.get_names(exchange_code, stock_code)
#
#     def preview_order(self, stock_code="", exchange_code="", product="", order_type="", price="", action="",
#                       quantity="", expiry_date="", right="", strike_price="", specialflag="", stoploss="",
#                       order_rate_fresh=""):
#         if self.api_handler:
#             return self.api_handler.preview_order(stock_code, exchange_code, product, order_type, price, action,
#                                                   quantity, expiry_date, right, strike_price, specialflag, stoploss,
#                                                   order_rate_fresh)
#
#     def limit_calculator(self, strike_price, product_type, expiry_date, underlying, exchange_code, order_flow,
#                          stop_loss_trigger, option_type, source_flag, limit_rate, order_reference, available_quantity,
#                          market_type, fresh_order_limit):
#         if self.api_handler:
#             return self.api_handler.limit_calculator(strike_price, product_type, expiry_date, underlying, exchange_code,
#                                                      order_flow, stop_loss_trigger, option_type, source_flag,
#                                                      limit_rate, order_reference, available_quantity, market_type,
#                                                      fresh_order_limit)
#
#     def margin_calculator(self, lists, exchange_code):
#         if self.api_handler:
#             return self.api_handler.margin_calculator(lists, exchange_code)
#
#     def get_elapsed_time(self):
#         return {"ICICI": self._el_time}
#
#     def get_access_token_for_websocket(self):
#         return {"session_token": self.api_session,
#                 "api_key": self.api_key,
#                 "api_secret": self.secret_key}
#
#
# class ApificationBreeze():
#     def __init__(self, breeze_instance):
#         self.breeze = breeze_instance
#         self.hostname = configs.API_URL
#         self.base64_session_token = base64.b64encode(
#             (self.breeze.user_id + ":" + self.breeze.session_key).encode('ascii')).decode('ascii')
#
#     def error_exception(self, func_name, error):
#         message = "{0}() Error".format(func_name)
#         raise Exception(message).with_traceback(error.__traceback__)
#
#     def validation_error_response(self, message):
#         return {
#             "Success": "",
#             "Status": 500,
#             "Error": message
#         }
#
#     def generate_headers(self, body):
#         try:
#             current_date = datetime.utcnow().isoformat()[:19] + '.000Z'
#             checksum = sha256(
#                 (current_date + body + self.breeze.secret_key).encode("utf-8")).hexdigest()
#             headers = {
#                 "Content-Type": "application/json",
#                 'X-Checksum': "token " + checksum,
#                 'X-Timestamp': current_date,
#                 'X-AppKey': self.breeze.api_key,
#                 'X-SessionToken': self.base64_session_token,
#                 'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_5_8) AppleWebKit/534.50.2 (KHTML, like Gecko) Version/5.0.6 Safari/533.22.3'
#             }
#             return headers
#         except Exception as e:
#             self.error_exception(self.generate_headers.__name__, e)
#
#     def make_request(self, method, endpoint, body, headers):
#         try:
#             url = self.hostname + endpoint
#             if method == req_type.GET:
#                 res = requests.get(url=url, data=body, headers=headers)
#                 self.breeze._el_time = res.elapsed.total_seconds()
#                 return res
#             elif method == req_type.POST:
#                 res = requests.post(url=url, data=body, headers=headers)
#                 self.breeze._el_time = res.elapsed.total_seconds()
#                 return res
#             elif method == req_type.PUT:
#                 res = requests.put(url=url, data=body, headers=headers)
#                 return res
#             elif method == req_type.DELETE:
#                 res = requests.delete(url=url, data=body, headers=headers)
#                 return res
#         except Exception as e:
#             self.error_exception(except_message.API_REQUEST_EXCEPTION.value.format(method, url), e)
#
#     def get_customer_details(self, api_session=""):
#         try:
#             if api_session == "" or api_session == None:
#                 return self.validation_error_response(resp_message.API_SESSION_ERROR.value)
#             headers = {
#                 "Content-Type": "application/json"
#             }
#             body = {
#                 "SessionToken": api_session,
#                 "AppKey": self.breeze.api_key,
#             }
#             body = json.dumps(body, separators=(',', ':'))
#             response = self.make_request(
#                 req_type.GET, api_endpoint.CUST_DETAILS.value, body, headers)
#             response = response.json()
#             if 'Success' in response and response['Success'] != None and 'session_token' in response['Success']:
#                 del response['Success']['session_token']
#             return response
#         except Exception as e:
#             self.error_exception(self.get_customer_details.__name__, e)
#
#     def get_demat_holdings(self):
#         try:
#             body = {}
#             body = json.dumps(body, separators=(',', ':'))
#             headers = self.generate_headers(body)
#             response = self.make_request(req_type.GET, api_endpoint.DEMAT_HOLDING.value, body, headers)
#             response = response.json()
#             return response
#         except Exception as e:
#             self.error_exception(self.get_demat_holdings.__name__, e)
#
#     def get_funds(self):
#         try:
#             body = {}
#             body = json.dumps(body, separators=(',', ':'))
#             headers = self.generate_headers(body)
#             response = self.make_request(req_type.GET, api_endpoint.FUND.value, body, headers)
#             response = response.json()
#             return response
#         except Exception as e:
#             self.error_exception(self.get_funds.__name__, e)
#
#     def set_funds(self, transaction_type="", amount="", segment=""):
#         try:
#             if transaction_type == "" or transaction_type == None or amount == "" or amount == None or segment == "" or segment == None:
#                 if transaction_type == "" or transaction_type == None:
#                     return self.validation_error_response(resp_message.BLANK_TRANSACTION_TYPE.value)
#                 elif amount == "" or amount == None:
#                     return self.validation_error_response(resp_message.BLANK_AMOUNT.value)
#                 elif segment == "" or segment == None:
#                     return self.validation_error_response(resp_message.BLANK_SEGMENT.value)
#             elif transaction_type.lower() not in configs.TRANSACTION_TYPES:
#                 return self.validation_error_response(resp_message.TRANSACTION_TYPE_ERROR.value)
#             elif not int(amount) > 0:
#                 return self.validation_error_response(resp_message.ZERO_AMOUNT_ERROR.value)
#             body = {
#                 "transaction_type": transaction_type,
#                 "amount": amount,
#                 "segment": segment
#             }
#             body = json.dumps(body, separators=(',', ':'))
#             headers = self.generate_headers(body)
#             response = self.make_request(req_type.POST, api_endpoint.FUND.value, body, headers)
#             response = response.json()
#             return response
#         except Exception as e:
#             self.error_exception(self.set_funds.__name__, e)
#
#     def get_historical_data(self, interval="", from_date="", to_date="", stock_code="", exchange_code="",
#                             product_type="", expiry_date="", right="", strike_price=""):
#         try:
#             if interval == "" or interval == None:
#                 return self.validation_error_response(resp_message.BLANK_INTERVAL.value)
#             elif interval.lower() not in configs.INTERVAL_TYPES:
#                 return self.validation_error_response(resp_message.INTERVAL_TYPE_ERROR.value)
#             elif exchange_code == "" or exchange_code == None:
#                 return self.validation_error_response(resp_message.BLANK_EXCHANGE_CODE.value)
#             elif exchange_code.lower() not in configs.EXCHANGE_CODES_HIST:
#                 return self.validation_error_response(resp_message.EXCHANGE_CODE_ERROR.value)
#             elif from_date == "" or from_date == None:
#                 return self.validation_error_response(resp_message.BLANK_FROM_DATE.value)
#             elif to_date == "" or to_date == None:
#                 return self.validation_error_response(resp_message.BLANK_TO_DATE.value)
#             elif stock_code == "" or stock_code == None:
#                 return self.validation_error_response(resp_message.BLANK_STOCK_CODE.value)
#             elif exchange_code.lower() == "nfo":
#                 if product_type == "" or product_type == None:
#                     return self.validation_error_response(resp_message.BLANK_PRODUCT_TYPE_NFO.value)
#                 elif product_type.lower() not in configs.PRODUCT_TYPES_HIST:
#                     return self.validation_error_response(resp_message.PRODUCT_TYPE_ERROR_NFO.value)
#                 elif product_type.lower() == "options" and (strike_price == "" or strike_price == None):
#                     return self.validation_error_response(resp_message.BLANK_STRIKE_PRICE.value)
#                 elif expiry_date == "" or expiry_date == None:
#                     return self.validation_error_response(resp_message.BLANK_EXPIRY_DATE.value)
#
#             if interval == '1minute':
#                 interval = 'minute'
#             elif interval == '1day':
#                 interval = 'day'
#             body = {
#                 "interval": interval,
#                 "from_date": from_date,
#                 "to_date": to_date,
#                 "stock_code": stock_code,
#                 "exchange_code": exchange_code
#             }
#             if product_type != "" and product_type != None:
#                 body["product_type"] = product_type
#             if expiry_date != "" and expiry_date != None:
#                 body["expiry_date"] = expiry_date
#             if strike_price != "" and strike_price != None:
#                 body["strike_price"] = strike_price
#             if right != "" and right != None:
#                 body["right"] = right
#             body = json.dumps(body, separators=(',', ':'))
#             headers = self.generate_headers(body)
#             response = self.make_request(
#                 req_type.GET, api_endpoint.HIST_CHART.value, body, headers)
#             response = response.json()
#             return response
#         except Exception as e:
#             self.error_exception(self.get_historical_data.__name__, e)
#
#     def get_historical_data_v2(self, interval="", from_date="", to_date="", stock_code="", exchange_code="",
#                                product_type="", expiry_date="", right="", strike_price=""):
#         try:
#             if interval == "" or interval == None:
#                 return self.validation_error_response(resp_message.BLANK_INTERVAL.value)
#             elif interval.lower() not in configs.INTERVAL_TYPES_HIST_V2:
#                 return self.validation_error_response(resp_message.INTERVAL_TYPE_ERROR_HIST_V2.value)
#             elif exchange_code == "" or exchange_code == None:
#                 return self.validation_error_response(resp_message.BLANK_EXCHANGE_CODE.value)
#             elif exchange_code.lower() not in configs.EXCHANGE_CODES_HIST_V2:
#                 return self.validation_error_response(resp_message.EXCHANGE_CODE_HIST_V2_ERROR.value)
#             elif from_date == "" or from_date == None:
#                 return self.validation_error_response(resp_message.BLANK_FROM_DATE.value)
#             elif to_date == "" or to_date == None:
#                 return self.validation_error_response(resp_message.BLANK_TO_DATE.value)
#             elif stock_code == "" or stock_code == None:
#                 return self.validation_error_response(resp_message.BLANK_STOCK_CODE.value)
#             elif exchange_code.lower() in configs.FNO_EXCHANGE_TYPES:
#                 if product_type == "" or product_type == None:
#                     return self.validation_error_response(resp_message.BLANK_PRODUCT_TYPE_HIST_V2.value)
#                 elif product_type.lower() not in configs.PRODUCT_TYPES_HIST_V2:
#                     return self.validation_error_response(resp_message.PRODUCT_TYPE_ERROR_HIST_V2.value)
#                 elif product_type.lower() == "options" and (strike_price == "" or strike_price == None):
#                     return self.validation_error_response(resp_message.BLANK_STRIKE_PRICE.value)
#                 elif expiry_date == "" or expiry_date == None:
#                     return self.validation_error_response(resp_message.BLANK_EXPIRY_DATE.value)
#
#             url_params = {
#                 "interval": interval,
#                 "from_date": from_date,
#                 "to_date": to_date,
#                 "stock_code": stock_code,
#                 "exch_code": exchange_code
#             }
#             if product_type != "" and product_type != None:
#                 url_params["product_type"] = product_type
#             if expiry_date != "" and expiry_date != None:
#                 url_params["expiry_date"] = expiry_date
#             if strike_price != "" and strike_price != None:
#                 url_params["strike_price"] = strike_price
#             if right != "" and right != None:
#                 url_params["right"] = right
#             headers = {
#                 "Content-Type": "application/json",
#                 'X-SessionToken': self.base64_session_token,
#                 'apikey': self.breeze.api_key
#             }
#             url = configs.BREEZE_NEW_URL + api_endpoint.HIST_CHART.value
#             response = requests.get(url=url, params=url_params, headers=headers)
#             response = response.json()
#             return response
#         except Exception as e:
#             self.error_exception(self.get_historical_data_v2.__name__, e)
#
#     def add_margin(self, product_type="", stock_code="", exchange_code="", settlement_id="", add_amount="",
#                    margin_amount="", open_quantity="", cover_quantity="", category_index_per_stock="", expiry_date="",
#                    right="", contract_tag="", strike_price="", segment_code=""):
#         try:
#             if exchange_code == "" or exchange_code == None:
#                 return self.validation_error_response(resp_message.BLANK_EXCHANGE_CODE.value)
#             elif product_type != "" and product_type != None and product_type.lower() not in configs.PRODUCT_TYPES:
#                 return self.validation_error_response(resp_message.PRODUCT_TYPE_ERROR.value)
#             elif right != "" and right != None and right.lower() not in configs.RIGHT_TYPES:
#                 return self.validation_error_response(resp_message.RIGHT_TYPE_ERROR.value)
#
#             body = {
#                 "exchange_code": exchange_code
#             }
#             if product_type != "" and product_type != None:
#                 body["product_type"] = product_type
#             if stock_code != "" and stock_code != None:
#                 body["stock_code"] = stock_code
#             if cover_quantity != "" and cover_quantity != None:
#                 body["cover_quantity"] = cover_quantity
#             if category_index_per_stock != "" and category_index_per_stock != None:
#                 body["category_index_per_stock"] = category_index_per_stock
#             if contract_tag != "" and contract_tag != None:
#                 body["contract_tag"] = contract_tag
#             if margin_amount != "" and margin_amount != None:
#                 body["margin_amount"] = margin_amount
#             if expiry_date != "" and expiry_date != None:
#                 body["expiry_date"] = expiry_date
#             if right != "" and right != None:
#                 body["right"] = right
#             if strike_price != "" and strike_price != None:
#                 body["strike_price"] = strike_price
#             if segment_code != "" and segment_code != None:
#                 body["segment_code"] = segment_code
#             if settlement_id != "" and settlement_id != None:
#                 body["settlement_id"] = settlement_id
#             if add_amount != "" and add_amount != None:
#                 body["add_amount"] = add_amount
#             if open_quantity != "" and open_quantity != None:
#                 body["open_quantity"] = open_quantity
#             body = json.dumps(body, separators=(',', ':'))
#             headers = self.generate_headers(body)
#             response = self.make_request(req_type.POST, api_endpoint.MARGIN.value, body, headers)
#             response = response.json()
#             return response
#         except Exception as e:
#             self.error_exception(self.add_margin.__name__, e)
#
#     def get_margin(self, exchange_code=""):
#         try:
#             if exchange_code == "" or exchange_code == None:
#                 return self.validation_error_response(resp_message.BLANK_EXCHANGE_CODE.value)
#
#             body = {
#                 "exchange_code": exchange_code
#             }
#             body = json.dumps(body, separators=(',', ':'))
#             headers = self.generate_headers(body)
#             response = self.make_request(req_type.GET, api_endpoint.MARGIN.value, body, headers)
#             response = response.json()
#             return response
#         except Exception as e:
#             self.error_exception(self.get_margin.__name__, e)
#
#     # def place_order(self, stock_code="", exchange_code="", product="", action="", order_type="", stoploss="", quantity="", price="", validity="", validity_date="", disclosed_quantity="", expiry_date="", right="", strike_price="", user_remark="",order_type_fresh="",order_rate_fresh="",settlement_id = "",order_segment_code = "", lot_size=""):
#     #     try:
#     #         if stock_code == "" or stock_code == None or exchange_code == "" or exchange_code == None or product == "" or product == None or action == "" or action == None or order_type == "" or order_type == None or quantity == "" or quantity == None or price == "" or price == None or action == "" or action == None:
#     #             if stock_code == "" or stock_code == None:
#     #                 return self.validation_error_response(resp_message.BLANK_STOCK_CODE.value)
#     #             elif exchange_code == "" or exchange_code == None:
#     #                 return self.validation_error_response(resp_message.BLANK_EXCHANGE_CODE.value)
#     #             elif product == "" or product == None:
#     #                 return self.validation_error_response(resp_message.BLANK_PRODUCT_TYPE.value)
#     #             elif action == "" or action == None:
#     #                 return self.validation_error_response(resp_message.BLANK_ACTION.value)
#     #             elif order_type == "" or order_type == None:
#     #                 return self.validation_error_response(resp_message.BLANK_ORDER_TYPE.value)
#     #             elif quantity == "" or quantity == None:
#     #                 return self.validation_error_response(resp_message.BLANK_QUANTITY.value)
#     #             elif validity == "" or validity == None:
#     #                 return self.validation_error_response(resp_message.BLANK_VALIDITY.value)
#     #         elif product.lower() not in configs.PRODUCT_TYPES:
#     #             return self.validation_error_response(resp_message.PRODUCT_TYPE_ERROR.value)
#     #         elif action.lower() not in configs.ACTION_TYPES:
#     #             return self.validation_error_response(resp_message.ACTION_TYPE_ERROR.value)
#     #         elif order_type.lower() not in configs.ORDER_TYPES:
#     #             return self.validation_error_response(resp_message.ORDER_TYPE_ERROR.value)
#     #         elif validity.lower() not in configs.VALIDITY_TYPES:
#     #             return self.validation_error_response(resp_message.VALIDITY_TYPE_ERROR.value)
#     #         elif right != "" and right != None and right.lower() not in configs.RIGHT_TYPES:
#     #             return self.validation_error_response(resp_message.RIGHT_TYPE_ERROR.value)
#     #         quantity= int(quantity) * int(lot_size)
#     #         body = {
#     #             "stock_code":stock_code,
#     #             "exchange_code": exchange_code.upper(),
#     #             "product": product,
#     #             "action": action,
#     #             "order_type": order_type.lower(),
#     #             "quantity": quantity,
#     #             "price": price,
#     #             "validity": validity,
#     #             "settlement_id" : settlement_id,
#     #             "order_segment_code" : order_segment_code
#     #         }
#     #         if(exchange_code in ('NFO','BFO','MCX')):
#     #             months = {
#     #                 "Jan": "01", "Feb": "02", "Mar": "03", "Apr": "04","May": "05", "Jun": "06", "Jul": "07", "Aug": "08","Sep": "09", "Oct": "10", "Nov": "11", "Dec": "12"
#     #             }
#     #             #OPT-NIFTY-20-Feb-2025-24400-CE
#     #             parts = stock_code.split("-")
#     #             body["stock_code"] = parts[1]
#     #             #body["validity_date"] = f"{parts[4]}-{months[parts[3]]}-{parts[2]}T06:00:00.000Z"
#     #             body["expiry_date"] = f"{parts[4]}-{months[parts[3]]}-{parts[2]}T06:00:00.000Z"
#     #             body["right"] = "call" if parts[6]=='CE' else 'put'
#     #             body["strike_price"] = parts[5]
#     #
#     #         if stoploss != "" and stoploss != None:
#     #             body["stoploss"] = stoploss
#     #         if validity_date != "" and validity_date != None:
#     #             body["validity_date"] = validity_date
#     #         if disclosed_quantity != "" and disclosed_quantity != None:
#     #             body["disclosed_quantity"] = disclosed_quantity
#     #         if expiry_date != "" and expiry_date != None:
#     #             body["expiry_date"] = expiry_date
#     #         if right != "" and right != None:
#     #             body["right"] = right
#     #         if strike_price != "" and strike_price != None:
#     #             body["strike_price"] = strike_price
#     #         if user_remark != "" and user_remark != None:
#     #             body["user_remark"] = user_remark
#     #         if(order_type_fresh != "" and order_type_fresh != None):
#     #             body['order_type_fresh'] = order_type_fresh
#     #         if(order_rate_fresh != "" and order_rate_fresh != None):
#     #             body['order_rate_fresh'] = order_rate_fresh
#     #
#     #         body = json.dumps(body, separators=(',', ':'))
#     #         print("body_square_off", body)
#     #         headers = self.generate_headers(body)
#     #         response = self.make_request(req_type.POST, api_endpoint.ORDER.value, body, headers)
#     #         response = response.json()
#     #         return response
#     #     except Exception as e:
#     #         self.error_exception(self.place_order.__name__,e)
#
#     # def parse_stock_code(self, stock_code):
#     #     print("stock_code_parse", stock_code)
#     #     """
#     #     Parses stock_code for options trading to extract expiry date, right, and strike price.
#     #     Expected format: "OPT-NIFTY-20-Feb-2025-24400-CE"
#     #     """
#     #     try:
#     #         months = {
#     #             "Jan": "01", "Feb": "02", "Mar": "03", "Apr": "04", "May": "05", "Jun": "06",
#     #             "Jul": "07", "Aug": "08", "Sep": "09", "Oct": "10", "Nov": "11", "Dec": "12"
#     #         }
#     #         parts = stock_code.split("-")
#     #         print("partsstock", parts)
#     #         if len(parts) < 7:
#     #             print(f"Invalid stock_code format: {stock_code}")
#     #             return None
#     #
#     #         expiry_date = f"{parts[4]}-{months.get(parts[3], '00')}-{parts[2]}T06:00:00.000Z"
#     #         right = "call" if parts[6] == "CE" else "put"
#     #         strike_price = parts[5]
#     #
#     #         return {
#     #             "stock_code": parts[1],
#     #             "expiry_date": expiry_date,
#     #             "right": right,
#     #             "strike_price": strike_price
#     #         }
#     #     except Exception as e:
#     #         print(f"Error parsing stock_code: {e}")
#     #         return None
#
#     def parse_stock_code(self, stock_code):
#         print("stock_code_parse", stock_code)
#         """
#         Parses stock_code for options trading to extract expiry date, right, and strike price.
#         Expected format: "NIFTY 07 MAR 2025 CE 23150.00"
#         """
#
#         try:
#             months = {
#                 "JAN": "01", "FEB": "02", "MAR": "03", "APR": "04", "MAY": "05", "JUN": "06",
#                 "JUL": "07", "AUG": "08", "SEP": "09", "OCT": "10", "NOV": "11", "DEC": "12"
#             }
#
#             # Split by spaces instead of '-'
#             parts = stock_code.split()
#             print("partsstock", parts)
#
#             # Validate length (must be at least 5 elements)
#             if len(parts) < 5:
#                 print(f"Invalid stock_code format: {stock_code}")
#                 return None
#
#             # Extract expiry date components
#             day, month, year = parts[1], parts[2].upper(), parts[3]
#             expiry_date = f"{year}-{months.get(month, '00')}-{day}T06:00:00.000Z"
#
#             # Determine if it's a Call or Put option
#             right = "call" if parts[4].upper() == "CE" else "put"
#
#             # Extract strike price (convert to int if possible)
#             try:
#                 strike_price = int(float(parts[5]))  # Convert 23150.00 → 23150
#             except ValueError:
#                 print(f"Invalid strike price: {parts[5]}")
#                 return None
#
#             return {
#                 "stock_code": parts[0],  # "NIFTY"
#                 "expiry_date": expiry_date,
#                 "right": right,
#                 "strike_price": strike_price
#             }
#
#         except Exception as e:
#             print(f"Error parsing stock_code: {e}")
#             return None
#
#     import json
#
#     def place_order(self, stock_code="", exchange_code="", product="", action="", order_type="",
#                     stoploss="", quantity="", price="", validity="", validity_date="", disclosed_quantity="",
#                     expiry_date="", right="", strike_price="", user_remark="", order_type_fresh="",
#                     order_rate_fresh="", settlement_id="", order_segment_code="", lot_size=1):
#         global value, field
#         try:
#             # Define required parameters
#             print("stock_code", stock_code)
#             required_fields = {
#                 "stock_code": stock_code, "exchange_code": exchange_code, "product": product, "action": action,
#                 "order_type": order_type, "quantity": quantity, "price": price, "validity": validity,
#                 "lot_size": lot_size
#             }
#             print("required_fields", required_fields)
#
#             try:
#                 for field, value in required_fields.items():
#                     print(f"ffield:{field}, v:{value}")
#             except Exception as e:
#                 print(f"Error parsing required fields: {e}")
#
#             if not value:
#                 print("value", value)
#                 return self.validation_error_response(getattr(resp_message, f"BLANK_{field.upper()}").value)
#             print("product_2341", product)
#             # Validate configs
#             try:
#                 if product.lower() not in configs.PRODUCT_TYPES:
#                     return self.validation_error_response(resp_message.PRODUCT_TYPE_ERROR.value)
#                 if action.lower() not in configs.ACTION_TYPES:
#                     return self.validation_error_response(resp_message.ACTION_TYPE_ERROR.value)
#                 if order_type.lower() not in configs.ORDER_TYPES:
#                     return self.validation_error_response(resp_message.ORDER_TYPE_ERROR.value)
#                 if validity.lower() not in configs.VALIDITY_TYPES:
#                     return self.validation_error_response(resp_message.VALIDITY_TYPE_ERROR.value)
#                 if right and right.lower() not in configs.RIGHT_TYPES:
#                     return self.validation_error_response(resp_message.RIGHT_TYPE_ERROR.value)
#             except Exception as e:
#                 print(f"Error validating configs: {e}")
#
#             # Convert quantity to lot size
#             # lot_size = 1
#             print("quantity_int", quantity)
#             print("lot_size_lot", lot_size)
#             quantity = int(quantity) * int(lot_size)
#             # quantity = int(quantity)
#
#             # Create request body
#             body = {
#                 "stock_code": stock_code,
#                 "exchange_code": exchange_code.upper(),
#                 "product": product,
#                 "action": action,
#                 "order_type": order_type.lower(),
#                 "quantity": quantity,
#                 "price": price,
#                 "validity": validity,
#                 "settlement_id": settlement_id,
#                 "order_segment_code": order_segment_code
#             }
#
#             # Special handling for options & futures (NFO, BFO, MCX)
#             if exchange_code in {"NFO", "BFO", "MCX"}:
#                 parsed_data = self.parse_stock_code(stock_code)
#                 print("parsed_dataexchange", parsed_data)
#                 if parsed_data:
#                     body.update(parsed_data)
#
#             # Add optional fields if provided
#             optional_fields = {
#                 "stoploss": stoploss, "validity_date": validity_date, "disclosed_quantity": disclosed_quantity,
#                 "expiry_date": expiry_date, "right": right, "strike_price": strike_price,
#                 "user_remark": user_remark, "order_type_fresh": order_type_fresh, "order_rate_fresh": order_rate_fresh
#             }
#             for key, value in optional_fields.items():
#                 if value:
#                     body[key] = value
#
#             # Convert body to JSON
#             body = json.dumps(body, separators=(',', ':'))
#             print("Order request body:", body)
#
#             headers = self.generate_headers(body)
#             response = self.make_request(req_type.POST, api_endpoint.ORDER.value, body, headers)
#
#             return response.json()
#
#         except Exception as e:
#             self.error_exception(self.place_order.__name__, e)
#
#     def get_order_detail(self, exchange_code, order_id):
#         try:
#             if exchange_code == "" or exchange_code == None or order_id == "" or order_id == None:
#                 if exchange_code == "" or exchange_code == None:
#                     return self.validation_error_response(resp_message.BLANK_EXCHANGE_CODE.value)
#                 elif order_id == "" or order_id == None:
#                     return self.validation_error_response(resp_message.BLANK_ORDER_ID.value)
#
#             body = {
#                 "exchange_code": exchange_code,
#                 "order_id": order_id
#             }
#             body = json.dumps(body, separators=(',', ':'))
#             headers = self.generate_headers(body)
#             response = self.make_request(req_type.GET, api_endpoint.ORDER.value, body, headers)
#             response = response.json()
#             return response
#         except Exception as e:
#             self.error_exception(self.get_order_detail.__name__, e)
#
#     def get_order_list(self, exchange_code, from_date, to_date, **kwargs):
#         try:
#             if exchange_code == "" or exchange_code == None or from_date == "" or from_date == None or to_date == "" or to_date == None:
#                 if exchange_code == "" or exchange_code == None:
#                     return self.validation_error_response(resp_message.BLANK_EXCHANGE_CODE.value)
#                 elif from_date == "" or from_date == None:
#                     return self.validation_error_response(resp_message.BLANK_FROM_DATE.value)
#                 elif to_date == "" or to_date == None:
#                     return self.validation_error_response(resp_message.BLANK_TO_DATE.value)
#
#             body = {
#                 "exchange_code": exchange_code,
#                 "from_date": from_date,
#                 "to_date": to_date
#             }
#             body = json.dumps(body, separators=(',', ':'))
#             headers = self.generate_headers(body)
#             response = self.make_request(req_type.GET, api_endpoint.ORDER.value, body, headers)
#             response = response.json()
#             return response
#         except Exception as e:
#             self.error_exception(self.get_order_list.__name__, e)
#
#     def cancel_order(self, exchange_code, order_id):
#         try:
#             if exchange_code == "" or exchange_code == None or order_id == "" or order_id == None:
#                 if exchange_code == "" or exchange_code == None:
#                     return self.validation_error_response(resp_message.BLANK_EXCHANGE_CODE.value)
#                 elif order_id == "" or order_id == None:
#                     return self.validation_error_response(resp_message.BLANK_ORDER_ID.value)
#
#             body = {
#                 "exchange_code": exchange_code,
#                 "order_id": order_id
#             }
#             body = json.dumps(body, separators=(',', ':'))
#             headers = self.generate_headers(body)
#             response = self.make_request(req_type.DELETE, api_endpoint.ORDER.value, body, headers)
#             response = response.json()
#             return response
#         except Exception as e:
#             self.error_exception(self.cancel_order.__name__, e)
#
#     def modify_order(self, order_id, exchange_code, order_type, stoploss, quantity, price, validity, disclosed_quantity,
#                      validity_date):
#         try:
#             if exchange_code == "" or exchange_code == None or order_id == "" or order_id == None:
#                 if exchange_code == "" or exchange_code == None:
#                     return self.validation_error_response(resp_message.BLANK_EXCHANGE_CODE.value)
#                 elif order_id == "" or order_id == None:
#                     return self.validation_error_response(resp_message.BLANK_ORDER_ID.value)
#             elif order_type != "" and order_type != None and order_type.lower() not in configs.ORDER_TYPES:
#                 return self.validation_error_response(resp_message.ORDER_TYPE_ERROR.value)
#             elif validity != "" and validity != None and validity.lower() not in configs.VALIDITY_TYPES:
#                 return self.validation_error_response(resp_message.VALIDITY_TYPE_ERROR.value)
#
#             body = {
#                 "order_id": order_id,
#                 "exchange_code": exchange_code.upper(),
#             }
#             if order_type != "" and order_type != None:
#                 body["order_type"] = order_type.lower()
#             if stoploss != "" and stoploss != None:
#                 body["stoploss"] = stoploss
#             if quantity != "" and quantity != None:
#                 body["quantity"] = quantity
#             if price != "" and price != None:
#                 body["price"] = price
#             if validity != "" and validity != None:
#                 body["validity"] = validity
#             if disclosed_quantity != "" and disclosed_quantity != None:
#                 body["disclosed_quantity"] = disclosed_quantity
#             if validity_date != "" and validity_date != None:
#                 body["validity_date"] = validity_date
#             body = json.dumps(body, separators=(',', ':'))
#             headers = self.generate_headers(body)
#             response = self.make_request(req_type.PUT, api_endpoint.ORDER.value, body, headers)
#             response = response.json()
#             return response
#         except Exception as e:
#             self.error_exception(self.modify_order.__name__, e)
#
#     def get_portfolio_holdings(self, exchange_code, from_date, to_date, stock_code, portfolio_type):
#         try:
#             if exchange_code == "" or exchange_code == None:
#                 return self.validation_error_response(resp_message.BLANK_EXCHANGE_CODE.value)
#
#             body = {
#                 "exchange_code": exchange_code,
#             }
#             if from_date != "" and from_date != None:
#                 body["from_date"] = from_date
#             if to_date != "" and to_date != None:
#                 body["to_date"] = to_date
#             if stock_code != "" and stock_code != None:
#                 body["stock_code"] = stock_code
#             if portfolio_type != "" and portfolio_type != None:
#                 body["portfolio_type"] = portfolio_type
#             body = json.dumps(body, separators=(',', ':'))
#             headers = self.generate_headers(body)
#             response = self.make_request(
#                 req_type.GET, api_endpoint.PORTFOLIO_HOLDING.value, body, headers)
#             response = response.json()
#             return response
#         except Exception as e:
#             self.error_exception(self.get_portfolio_holdings.__name__, e)
#
#     def get_portfolio_positions(self):
#         try:
#             body = {}
#             body = json.dumps(body, separators=(',', ':'))
#             headers = self.generate_headers(body)
#             response = self.make_request(
#                 req_type.GET, api_endpoint.PORTFOLIO_POSITION.value, body, headers)
#             response = response.json()
#             return response
#         except Exception as e:
#             self.error_exception(self.get_portfolio_positions.__name__, e)
#
#     def get_quotes(self, stock_code, exchange_code, expiry_date, product_type, right, strike_price):
#         try:
#             if exchange_code == "" or exchange_code == None or stock_code == "" or stock_code == None:
#                 if exchange_code == "" or exchange_code == None:
#                     return self.validation_error_response(resp_message.BLANK_EXCHANGE_CODE.value)
#                 if stock_code == "" or stock_code == None:
#                     return self.validation_error_response(resp_message.BLANK_STOCK_CODE.value)
#             elif product_type != "" and product_type != None and product_type.lower() not in configs.PRODUCT_TYPES:
#                 return self.validation_error_response(resp_message.PRODUCT_TYPE_ERROR.value)
#             elif right != "" and right != None and right.lower() not in configs.RIGHT_TYPES:
#                 return self.validation_error_response(resp_message.RIGHT_TYPE_ERROR.value)
#
#             body = {
#                 "stock_code": stock_code,
#                 "exchange_code": exchange_code
#             }
#             if expiry_date != "" and expiry_date != None:
#                 body["expiry_date"] = expiry_date
#             if product_type != "" and product_type != None:
#                 body["product_type"] = product_type
#             if right != "" and right != None:
#                 body["right"] = right
#             if strike_price != "" and strike_price != None:
#                 body["strike_price"] = strike_price
#             body = json.dumps(body, separators=(',', ':'))
#             headers = self.generate_headers(body)
#             response = self.make_request(req_type.GET, api_endpoint.QUOTE.value, body, headers)
#             response = response.json()
#             return response
#         except Exception as e:
#             self.error_exception(self.get_quotes.__name__, e)
#
#     def get_option_chain_quotes(self, stock_code, exchange_code, expiry_date, product_type, right, strike_price):
#         try:
#             if exchange_code == "" or exchange_code == None or exchange_code.lower() != "nfo":
#                 return self.validation_error_response(resp_message.OPT_CHAIN_EXCH_CODE_ERROR.value)
#             elif product_type == "" or product_type == None:
#                 return self.validation_error_response(resp_message.BLANK_PRODUCT_TYPE_NFO.value)
#             elif product_type.lower() != "futures" and product_type.lower() != "options":
#                 return self.validation_error_response(resp_message.PRODUCT_TYPE_ERROR_NFO.value)
#             elif stock_code == "" or stock_code == None:
#                 return self.validation_error_response(resp_message.BLANK_STOCK_CODE.value)
#             elif product_type.lower() == 'options':
#                 if ((expiry_date == "" or expiry_date == None) and (strike_price == "" or strike_price == None) and (
#                         right == "" or right == None)):
#                     return self.validation_error_response(resp_message.NFO_FIELDS_MISSING_ERROR.value)
#                 elif ((expiry_date != "" and expiry_date != None) and (strike_price == "" or strike_price == None) and (
#                         right == "" or right == None)):
#                     return self.validation_error_response(resp_message.BLANK_RIGHT_STRIKE_PRICE.value)
#                 elif ((expiry_date == "" or expiry_date == None) and (strike_price != "" or strike_price != None) and (
#                         right == "" or right == None)):
#                     return self.validation_error_response(resp_message.BLANK_RIGHT_EXPIRY_DATE.value)
#                 elif ((expiry_date == "" or expiry_date == None) and (strike_price == "" or strike_price == None) and (
#                         right != None or right != "")):
#                     return self.validation_error_response(resp_message.BLANK_EXPIRY_DATE_STRIKE_PRICE.value)
#                 elif ((right != "" and right != None) and (
#                         right.lower() != "call" and right.lower() != "put" and right.lower() != "others")):
#                     return self.validation_error_response(resp_message.RIGHT_TYPE_ERROR.value)
#
#             body = {
#                 "stock_code": stock_code,
#                 "exchange_code": exchange_code
#             }
#             if expiry_date != "" and expiry_date != None:
#                 body["expiry_date"] = expiry_date
#             if product_type != "" and product_type != None:
#                 body["product_type"] = product_type
#             if right != "" and right != None:
#                 body["right"] = right
#             if strike_price != "" and strike_price != None:
#                 body["strike_price"] = strike_price
#             body = json.dumps(body, separators=(',', ':'))
#             headers = self.generate_headers(body)
#             response = self.make_request(req_type.GET, api_endpoint.OPT_CHAIN.value, body, headers)
#             response = response.json()
#             return response
#         except Exception as e:
#             self.error_exception(self.get_option_chain_quotes.__name__, e)
#
#     def square_off(self, source_flag, stock_code, exchange_code, quantity, price, action, order_type, validity,
#                    stoploss, disclosed_quantity, protection_percentage, settlement_id, margin_amount, open_quantity,
#                    cover_quantity, product, expiry_date, right, strike_price, validity_date, trade_password, alias_name,
#                    order_reference, position_exchange_code, lot_size):
#         try:
#             body = {
#                 "source_flag": source_flag,
#                 "stock_code": stock_code,
#                 "exchange_code": exchange_code,
#                 "quantity": quantity,
#                 "price": price,
#                 "action": action,
#                 "order_type": order_type,
#                 "validity": validity,
#                 "stoploss_price": stoploss,
#                 "disclosed_quantity": disclosed_quantity,
#                 "protection_percentage": protection_percentage,
#                 "settlement_id": settlement_id,
#                 "margin_amount": margin_amount,
#                 "open_quantity": open_quantity,
#                 "cover_quantity": cover_quantity,
#                 "product_type": product,
#                 "expiry_date": expiry_date,
#                 "right": right,
#                 "strike_price": strike_price,
#                 "validity_date": validity_date,
#                 "alias_name": alias_name,
#                 "trade_password": trade_password,
#                 "order_reference": order_reference,
#                 "position_exchange_code": position_exchange_code,
#                 "lot_size": lot_size
#             }
#             body = json.dumps(body, separators=(',', ':'))
#             headers = self.generate_headers(body)
#             response = self.make_request(req_type.POST, api_endpoint.SQUARE_OFF.value, body, headers)
#             response = response.json()
#             return response
#         except Exception as e:
#             self.error_exception(self.square_off.__name__, e)
#
#     def get_trade_list(self, from_date, to_date, exchange_code, product_type, action, stock_code):
#         try:
#             if exchange_code == "" or exchange_code == None:
#                 return self.validation_error_response(resp_message.BLANK_EXCHANGE_CODE.value)
#             elif product_type != "" and product_type != None and product_type.lower() not in configs.PRODUCT_TYPES:
#                 return self.validation_error_response(resp_message.PRODUCT_TYPE_ERROR.value)
#             elif action != "" and action != None and action.lower() not in configs.ACTION_TYPES:
#                 return self.validation_error_response(resp_message.ACTION_TYPE_ERROR.value)
#
#             body = {
#                 "exchange_code": exchange_code,
#             }
#             if from_date != "" and from_date != None:
#                 body["from_date"] = from_date
#             if to_date != "" and to_date != None:
#                 body["to_date"] = to_date
#             if product_type != "" and product_type != None:
#                 body["product_type"] = product_type
#             if action != "" and action != None:
#                 body["action"] = action
#             if stock_code != "" and stock_code != None:
#                 body["stock_code"] = stock_code
#             body = json.dumps(body, separators=(',', ':'))
#             headers = self.generate_headers(body)
#             response = self.make_request(req_type.GET, api_endpoint.TRADE.value, body, headers)
#             response = response.json()
#             return response
#         except Exception as e:
#             self.error_exception(self.get_trade_list.__name__s, e)
#
#     def get_trade_detail(self, exchange_code, order_id):
#         try:
#             if exchange_code == "" or exchange_code == None:
#                 return self.validation_error_response(resp_message.BLANK_EXCHANGE_CODE.value)
#             elif order_id == "" or order_id == None:
#                 return self.validation_error_response(resp_message.BLANK_ORDER_ID.value)
#
#             body = {
#                 "exchange_code": exchange_code,
#                 "order_id": order_id
#             }
#             body = json.dumps(body, separators=(',', ':'))
#             headers = self.generate_headers(body)
#             response = self.make_request(req_type.GET, api_endpoint.TRADE.value, body, headers)
#             response = response.json()
#             return response
#         except Exception as e:
#             self.error_exception(self.get_trade_detail.__name__, e)
#
#     def get_names(self, exchange_code, stock_code):
#         try:
#             lexchange_code = exchange_code.lower()
#             stock_code = stock_code.upper()
#             mapper_exchangecode_to_file = configs.ISEC_NSE_CODE_MAP_FILE
#             required_file = zipfile.open(mapper_exchangecode_to_file.get(lexchange_code))
#
#             dataframe = pd.read_csv(required_file, sep=',', engine='python')
#
#             df2 = dataframe[(dataframe[' "ExchangeCode"'] == stock_code) | (dataframe[' "ShortName"'] == stock_code)]
#             if (len(df2) == 0):
#                 return self.validation_error_response(except_message.ISEC_NSE_STOCK_MAP_EXCEPTION.value)
#             requiredresult = df2[[' "ShortName"', ' "ExchangeCode"', 'Token', ' "CompanyName"']]
#
#             isec_stock = requiredresult[' "ShortName"'].to_string().split()[1]
#             token = " ".join(requiredresult['Token'].to_string().split()[1:])
#             exchange = requiredresult[' "ExchangeCode"'].to_string()
#             compname = " ".join(requiredresult[' "CompanyName"'].to_string().split()[1:])
#             if (" " in exchange):
#                 exchange = " ".join(exchange.split()[1:])
#
#             result = {
#                 'exchange_code': exchange_code,
#                 'exchange_stock_code': exchange,
#                 'isec_stock_code': isec_stock,
#                 'isec_token': token,
#                 'company name': compname,
#                 'isec_token_level1': str('4.1!') + str(token),
#                 'isec_token_level2': str('4.2!') + str(token)
#             }
#
#             return result
#         except Exception as e:
#             self.error_exception(self.get_names.__name__, e)
#
#     def limit_calculator(self, strike_price, product_type, expiry_date, underlying, exchange_code, order_flow,
#                          stop_loss_trigger, option_type, source_flag, limit_rate, order_reference, available_quantity,
#                          market_type, fresh_order_limit):
#         try:
#             if exchange_code == "" or exchange_code == None:
#                 return self.validation_error_response(resp_message.BLANK_EXCHANGE_CODE.value)
#             elif strike_price == "" or strike_price == None:
#                 return self.validation_error_response(resp_message.BLANK_STRIKE_PRICE.value)
#             elif product_type == "" or product_type == None:
#                 return self.validation_error_response(resp_message.BLANK_PRODUCT_TYPE_NFO.value)
#             elif underlying == "" or underlying == None:
#                 return self.validation_error_response(resp_message.UNDER_LYING_ERROR.value)
#             elif order_flow == "" or order_flow == None:
#                 return self.validation_error_response(resp_message.ORDER_FLOW.value)
#
#             elif stop_loss_trigger == "" or stop_loss_trigger == None:
#                 return self.validation_error_response(resp_message.STOP_LOSS_TRIGGER.value)
#
#             elif option_type == "" or option_type == None:
#                 return self.validation_error_response(resp_message.OPTION_TYPE.value)
#             elif source_flag == "" or source_flag == None:
#                 return self.validation_error_response(resp_message.SOURCE_FLAG.value)
#
#             elif market_type == "" or market_type == None:
#                 return self.validation_error_response(resp_message.MARKET_TYPE.value)
#
#             elif fresh_order_limit == "" or fresh_order_limit == None:
#                 return self.validation_error_response(resp_message.FRESH_ORDER_LIMIT.value)
#             body = {
#                 "strike_price": strike_price,
#                 "product_type": product_type,
#                 "expiry_date": expiry_date,
#                 "underlying": underlying,
#                 "exchange_code": exchange_code,
#                 "order_flow": order_flow,
#                 "stop_loss_trigger": stop_loss_trigger,
#                 "option_type": option_type,
#                 "source_flag": source_flag,
#                 "limit_rate": limit_rate,
#                 "order_reference": order_reference,
#                 "available_quantity": available_quantity,
#                 "market_type": market_type,
#                 "fresh_order_limit": fresh_order_limit
#             }
#             body = json.dumps(body, separators=(',', ':'))
#             headers = self.generate_headers(body)
#             response = self.make_request(req_type.POST, api_endpoint.LIMIT_CALCULATOR.value, body, headers)
#             response = response.json()
#             return response
#
#         except Exception as e:
#             self.error_exception(self.limit_calculator.__name__, e)
#
#     def margin_calculator(self, lists, exchange_code):
#         try:
#             body = {
#                 "list_of_positions": lists,
#                 "exchange_code": exchange_code
#             }
#             body = json.dumps(body, separators=(',', ':'))
#             headers = self.generate_headers(body)
#             response = self.make_request(req_type.POST, api_endpoint.MARGIN_CALULATOR.value, body, headers)
#             response = response.json()
#             return response
#         except Exception as e:
#             self.error_exception(self.margin_calculator.__name__, e)
#
#     def preview_order(self, stock_code="", exchange_code="", product="", order_type="", price="", action="",
#                       quantity="", expiry_date="", right="", strike_price="", specialflag="", stoploss="",
#                       order_rate_fresh=""):
#         try:
#             if exchange_code == "" or exchange_code == None:
#                 return self.validation_error_response(resp_message.BLANK_EXCHANGE_CODE.value)
#             elif product == "" or product == None:
#                 return self.validation_error_response(resp_message.PRODUCT_TYPE_ERROR.value)
#             elif stock_code == "" or stock_code == None:
#                 return self.validation_error_response(resp_message.BLANK_STOCK_CODE.value)
#             elif order_type == "" or order_type == None:
#                 return self.validation_error_response(resp_message.BLANK_ORDER_TYPE.value)
#             elif action == "" or action == None:
#                 return self.validation_error_response(resp_message.BLANK_ACTION.value)
#             elif right != "" and right != None and right.lower() not in configs.RIGHT_TYPES:
#                 return self.validation_error_response(resp_message.RIGHT_TYPE_ERROR.value)
#
#             body = {
#                 "stock_code": stock_code,
#                 "exchange_code": exchange_code,
#                 "product": product,
#                 "order_type": order_type,
#                 "price": price,
#                 "action": action,
#                 "quantity": quantity,
#                 "expiry_date": expiry_date,
#                 "right": right,
#                 "strike_price": strike_price,
#                 "specialflag": specialflag,
#                 "stoploss": stoploss,
#                 "order_rate_fresh": order_rate_fresh
#             }
#             body = json.dumps(body, separators=(',', ':'))
#             headers = self.generate_headers(body)
#             response = self.make_request(req_type.GET, "preview_order", body, headers)
#             response = response.json()
#             return response
#         except Exception as e:
#             self.error_exception(self.preview_order.__name__, e)
#
#     def get_order_status_v2(self, orderId, clientId):
#         return []