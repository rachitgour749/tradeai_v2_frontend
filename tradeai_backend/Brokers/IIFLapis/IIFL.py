import json
import logging
import threading
import traceback
from urllib.parse import urljoin

import requests
import urllib3
from requests.adapters import HTTPAdapter

from Brokers.CliDeps.XTSException import XTSDataException, XTSTokenException, XTSInputException
from Brokers.CliDeps import log_response
from sqlalchemy import create_engine, text
from TTTFEPS.settings import BASE_DIR

log = logging.getLogger(__name__)


class XTSCommon:

    def __init__(self, token=None, userID=None, isInvestorClient=None):
        self.token = token
        self.userID = userID
        self.isInvestorClient = isInvestorClient


class IIFLClient(XTSCommon):
    _default_root_uri = 'https://ttblaze.iifl.com:4000'  # 'https://ttblaze.iifl.com/interactive'
    _default_login_uri = _default_root_uri + "/user/session"
    _default_timeout = 3  # In seconds
    _accesspassword = '2021HostLookUpAccess'
    _version = 'interactive_1.0.1'
    _hostlookup_flag = True
    _ssl_flag = True

    # Constants
    # Products
    PRODUCT_MIS = "MIS"
    PRODUCT_NRML = "NRML"
    # Order types
    ORDER_TYPE_MARKET = "MARKET"
    ORDER_TYPE_LIMIT = "LIMIT"

    ORDER_TYPE_STOPMARKET = "STOPMARKET"
    ORDER_TYPE_STOPLIMIT = "STOPLIMIT"

    # Transaction type
    TRANSACTION_TYPE_BUY = "BUY"
    TRANSACTION_TYPE_SELL = "SELL"

    # Squareoff mode
    SQUAREOFF_DAYWISE = "DayWise"
    SQUAREOFF_NETWISE = "Netwise"

    # Squareoff position quantity types
    SQUAREOFFQUANTITY_EXACTQUANTITY = "ExactQty"
    SQUAREOFFQUANTITY_PERCENTAGE = "Percentage"

    # Validity
    VALIDITY_DAY = "DAY"

    # Exchange Segments
    EXCHANGE_NSECM = "NSECM"
    EXCHANGE_NSEFO = "NSEFO"
    EXCHANGE_NSECD = "NSECD"
    EXCHANGE_MCXFO = "MCXFO"
    EXCHANGE_BSECM = "BSECM"

    _routes = {
        # Interactive API endpoints
        "interactive.prefix": "interactive",
        "hostlookup.login": "/HostLookUp",
        "user.login": "/user/session",
        "user.logout": "/user/session",
        "user.profile": "/user/profile",
        "user.balance": "/user/balance",

        "orders": "/orders",
        "trades": "/orders/trades",
        "order.status": "/orders",
        "order.place": "/orders",
        "order.place.cover": "/orders/cover",
        "order.exit.cover": "/orders/cover",
        "order.modify": "/orders",
        "order.cancel": "/orders",
        "order.history": "/orders",

        "portfolio.positions": "/portfolio/positions",
        "portfolio.holdings": "/portfolio/holdings",
        "portfolio.positions.convert": "/portfolio/positions/convert",
        "portfolio.squareoff": "/portfolio/squareoff",

        # Market API endpoints
        "marketdata.prefix": "marketdata",
        "market.login": "/marketdata/auth/login",
        "market.logout": "/marketdata/auth/logout",

        "market.config": "/marketdata/config/clientConfig",

        "market.instruments.master": "/marketdata/instruments/master",
        "market.instruments.subscription": "/marketdata/instruments/subscription",
        "market.instruments.unsubscription": "/marketdata/instruments/subscription",
        "market.instruments.ohlc": "/marketdata/instruments/ohlc",
        "market.instruments.indexlist": "/marketdata/instruments/indexlist",
        "market.instruments.quotes": "/marketdata/instruments/quotes",

        "market.search.instrumentsbyid": '/marketdata/search/instrumentsbyid',
        "market.search.instrumentsbystring": '/marketdata/search/instruments',

        "market.instruments.instrument.series": "/marketdata/instruments/instrument/series",
        "market.instruments.instrument.equitysymbol": "/marketdata/instruments/instrument/symbol",
        "market.instruments.instrument.futuresymbol": "/marketdata/instruments/instrument/futureSymbol",
        "market.instruments.instrument.optionsymbol": "/marketdata/instruments/instrument/optionsymbol",
        "market.instruments.instrument.optiontype": "/marketdata/instruments/instrument/optionType",
        "market.instruments.instrument.expirydate": "/marketdata/instruments/instrument/expiryDate"
    }

    def __init__(self,
                 apiKey,
                 secretKey,
                 source,
                 client_code,
                 root=None,
                 debug=False,
                 timeout=None,
                 pool=None,
                 email=None,
                 disable_ssl=_ssl_flag, 
                 **kwargs):
        self.client_formal_name = None
        self.debug = debug
        self.apiKey = apiKey
        self.secretKey = secretKey
        self.source = source
        self.disable_ssl = disable_ssl
        self.root = root or self._default_root_uri
        self.timeout = timeout or self._default_timeout
        self.client_code = client_code
        self.uniqueKey = None
        self.connectionString = None
        self.Broker = "IIFL"
        self.__session = requests.Session()
        self.session_expiry_hook = None
        self._el_time = 0
        super().__init__()

        if pool:
            self.reqsession = requests.Session()
            reqadapter = HTTPAdapter(**pool)
            self.reqsession.mount("https://", reqadapter)
        else:
            self.reqsession = requests

        # disable requests SSL warning
        urllib3.disable_warnings()

    def _set_common_variables(self, access_token, isInvestorClient):
        """Set the `access_token` received after clients successful authentication."""
        super().__init__(access_token, isInvestorClient)

    def _login_url(self):
        """Get the remote login url to which clients user should be redirected to initiate the login flow."""
        return self._default_login_uri

    def hostlookup_login(self):
        response = {
            "description": "Failed to get host for login IIFL"
        }
        try:
            params = {
                "accesspassword": str(self._accesspassword),
                "version": str(self._version)
            }

            response = self._post("hostlookup.login", json.dumps(params))
            if "uniqueKey" in response['result']:
                self.connectionString = response['result']['connectionString']
                self.uniqueKey = response['result']['uniqueKey']
            return response
        except Exception as e:
            self.logiifl(f"(Exception: {e}) with message {response['description']}")

    def get_elapsed_time(self):
        return {"IIFL": self._el_time}

    def client_login(self):
        """Send the login url to which clients user should receive the token."""
        response = {'description': 'Unknown'}
        try:
            self.hostlookup_login()
            params = {
                "appKey": self.apiKey,
                "secretKey": self.secretKey,
                "source": self.source,
                "uniqueKey": self.uniqueKey

            }
            response = self._post("user.login", params)
            if response['type'] != 'error' and "token" in response['result']:
                self._set_common_variables(response['result']['token'],
                                           response['result']['isInvestorClient'])
                self.get_profile()
                log_str = f"Logged in!! ({response['result']['clientCodes']})"
            else:
                log_str = f"Login Failed!! ({response['description']})"
            self.logiifl(log_str)
            return response
        except Exception as e:
            self.logiifl(f"(Exception: {e}) with message {response['description']}")

    def logiifl(self, msg):
        log_response(f"IIFL: {self.client_code} {msg}")

    def order_book(self, clientID=None):
        """Request Order book gives states of all the orders placed by a user"""
        response = {'description': 'Unknown'}
        try:
            params = {}
            if not self.isInvestorClient:
                params['clientID'] = clientID
            response = self._get("order.status", params)
            if 'result' in response:
                for x in response['result']:
                    x['Broker'] = 'IIFL'
                    x['ProductType'] = self.get_product_type(x['ProductType'])
                    x["OrderStatus"] = x["OrderStatus"].replace('New', 'Pending')
                    x["OrderStatus"] = x["OrderStatus"].replace('Filled', 'Executed')
                    x["OrderStatus"] = x["OrderStatus"].replace('Replaced', 'Modified')
                    x["ClientName"] = self.client_formal_name
                    x["LotSize"] = self.getLotSize(x['ExchangeInstrumentID'])
                #print(response['result'])
                return response['result']
        except Exception as e:
            self.logiifl(f"(Exception: {e}) with message {response['description']}")

    def get_access_token_for_websocket(self):
        return {"access_token": self.token,
                "feed_token":None,
                "apiKey":self.apiKey,
                "client_code": self.client_code}
    
    def place_order(self,
                    exchangeSegment,
                    exchangeInstrumentID,
                    productType,
                    orderType,
                    orderSide,
                    timeInForce,
                    disclosedQuantity,
                    orderQuantity,
                    limitPrice,
                    stopPrice,
                    orderUniqueIdentifier,
                    clientID=None, proxy_config=None, proxy_auth=None, **kwargs):
        """To place an order"""
        log_response(f"Place Requested : {clientID}")
        response = {'description': 'Unknown'}
        try:
            lotsize = kwargs.get('lotsize',1)
            if exchangeSegment[-2:] == 'CM' and productType == 'NRML':
                productType = 'CNC' 

            #Conditional lot size multiplication
            if exchangeSegment.upper() not in ['MCX', 'MCXFO']:
                orderQuantity = orderQuantity * lotsize

            params = {
                "exchangeSegment": exchangeSegment,
                "exchangeInstrumentID": exchangeInstrumentID,
                "productType": productType,
                "orderType": orderType,
                "orderSide": orderSide,
                "timeInForce": timeInForce,
                "disclosedQuantity": disclosedQuantity,
                "orderQuantity": orderQuantity,
                "orderUniqueIdentifier": orderUniqueIdentifier,
                "apiOrderSource": clientID
            }
            params["limitPrice"] = 0 if orderType == "MARKET" else limitPrice
            params["stopPrice"] = 0 if orderType == "MARKET" else stopPrice

            if not self.isInvestorClient:
                params['clientID'] = clientID
            response = self._post('order.place', json.dumps(params), proxies=proxy_config, auth=proxy_auth)    
            if 'result' in response:
                response['AppOrderID'] = response['result']['AppOrderID']
            return response
        except Exception as e:
            self.logiifl(f"(Exception: {e}) with message {response['description']}")
            response = {'description': str(e)}
            return response

            
        
        
    def getLotSize(self, scripcode):
        int_scripcode = int(scripcode)
        query = f"""
            SELECT LotSize FROM scripbook where Scripcode = {int_scripcode}
        """

        with create_engine(f'sqlite:///{BASE_DIR / "db.sqlite3"}').connect() as connection:
            result = connection.execute(text(query)).fetchone()

        return int(result[0]) if result else None
    
    def square_off(self,
                    exchangeSegment,
                    exchangeInstrumentID,
                    productType,
                    orderType,
                    orderSide,
                    timeInForce,
                    disclosedQuantity,
                    orderQuantity,
                    limitPrice,
                    stopPrice,
                    orderUniqueIdentifier,
                    clientID=None,  proxy_config=None, proxy_auth=None, **kwargs
                    ):
        """To place an order"""
        log_response(f"Place Requested : {clientID}")
        response = {'description': 'Unknown'}
        try:
            lotsize = self.getLotSize(exchangeInstrumentID)
            if exchangeSegment[-2:] == 'CM' and productType == 'NRML':
                productType = 'CNC'
            params = {
                "exchangeSegment": exchangeSegment,
                "exchangeInstrumentID": exchangeInstrumentID,
                "productType": productType,
                "orderType": orderType,
                "orderSide": orderSide,
                "timeInForce": timeInForce,
                "disclosedQuantity": disclosedQuantity,
                "orderQuantity":orderQuantity, 
                "limitPrice": limitPrice,
                "stopPrice": stopPrice,
                "orderUniqueIdentifier": orderUniqueIdentifier
            }

            if not self.isInvestorClient:
                params['clientID'] = clientID
            response = self._post('order.place', json.dumps(params), proxies=proxy_config, auth=proxy_auth)
            if 'result' in response:
                response['AppOrderID'] = response['result']['AppOrderID']
            return response
        except Exception as e:
            self.logiifl(f"(Exception: {e}) with message {response['description']}")


    def get_profile(self, **kwargs):
        """Using session token user can access his profile stored with the broker, it's possible to retrieve it any
        point of time with the http: //ip:port/interactive/user/profile API. """
        response = {'description': 'Unknown'}
        try:
            params = {}
            if not self.isInvestorClient:
                params['clientID'] = self.client_code
            response = self._get('user.profile', params)
            self.client_formal_name = response['result']['ClientName']
            return response
        except Exception as e:
            self.logiifl(f"(Exception: {e}) with message {response['description']}")

    def get_balance(self, clientID=None):
        """Get Balance API call grouped under this category information related to limits on equities, derivative,
        upfront margin, available exposure and other RMS related balances available to the user."""
        try:
            params = {}
            if not self.isInvestorClient:
                params['clientID'] = clientID
            response = self._get('user.balance', params)
            if response and response.get('description') == 'OK':
                bal = response['result']['BalanceList'][0]['limitObject']['RMSSubLimits']
                bal['Broker'] = 'IIFL'
                bal['ClientName'] = self.client_formal_name
                return {clientID: bal}
            else:
                return {clientID: {}}
        except Exception as e:
            self.logiifl(f"(Exception: {e}) Response: {response}")
            return {clientID: {}}

    def checkStatus(self, clientID=None, **kwargs):
        """
        Check if the user is logged in to the system.
        return: True if the user is logged in, False otherwise.
        """
        try:
            params = {}
            if not self.isInvestorClient:
                params['clientID'] = clientID
            response = self._get('user.balance', params)
            return response and response.get('description') == 'OK'
        except Exception as e:
            return False
    
    def margin_Utilized(self, clientID:str=None, **kwargs) -> json:
        ltp = kwargs.get('ltp', None)
        used_percentage = kwargs.get('Percentage', None)
        try:
            margin = self.get_balance(clientID)
            for key, value in margin.items():
                available_balance = value['netMarginAvailable'] = round(float(value['netMarginAvailable']), 2)
                net_Available = value['cashAvailable'] = round(float(value['cashAvailable']), 2)
                marginUtilized = value['marginUtilized'] = round(float(value['marginUtilized']), 2)
        except:
            available_balance  = 'NA'
            net_Available = 'NA'
            marginUtilized = 'NA'
        response_json = {'client_code': self.client_code,
                         'client_formal_name': self.client_formal_name,
                         'invested_price_sum': marginUtilized,
                         'available_balance' : available_balance,
                         'ltp' : ltp,
                         'shares_qty' : self.calculate_quantity(available_balance, ltp),
                         'shares_qty_with_invested': self.calculate_quantity_with_invested(net_Available, used_percentage, ltp),
                         'broker' : self.Broker,
                         }
        try:
            params = {}
            if not self.isInvestorClient:
                params['clientID'] = clientID
            response = self._get('user.balance', params)
            if response['description'] == 'OK':
                response_json['margin_utilized'] = round(float(response['result']['BalanceList'][0]['limitObject']['RMSSubLimits']['marginUtilized']), 2)
        except Exception as e:
            print(str(e))
            
        return response_json   
    
    def calculate_quantity_with_invested(self, avlb_balance, used_percentage, stock_price):
        try:
            import math
            avlb_balance = float(avlb_balance)
            used_percentage = float(used_percentage)
            stock_price = float(stock_price)
            used_amount = avlb_balance * (used_percentage / 100)
            quantity = used_amount / stock_price
            rounded_quantity = math.floor(quantity) if quantity >= 1 else 0
            return rounded_quantity
        except:
            return 'NA'

    def calculate_quantity(self, avlb_balance, stock_price):
        try:
            import math
            avlb_balance = float(avlb_balance)
            stock_price = float(stock_price)
            quantity = avlb_balance / stock_price
            rounded_quantity = math.floor(quantity) if quantity >= 1 else 0
            return rounded_quantity
        except:
            return 'NA'


    def modify_order(self,
                     appOrderID,
                     modifiedProductType,
                     modifiedOrderType,
                     modifiedOrderQuantity,
                     modifiedDisclosedQuantity,
                     modifiedLimitPrice,
                     modifiedStopPrice,
                     modifiedTimeInForce,
                     orderUniqueIdentifier,
                     clientID=None,
                     traded_exchange=None,
                     lotsize=1,  proxy_config=None, proxy_auth=None,
                     **kwargs
                     ):
        """The facility to modify your open orders by allowing you to change limit order to market or vice versa,
        change Price or Quantity of the limit open order, change disclosed quantity or stop-loss of any
        open stop loss order. """
        response = {'description': 'Unknown'}
        try:
            response = {}
            appOrderID = int(appOrderID)

            if traded_exchange.upper() not in ['MCX', 'MCXFO']:
                modifiedOrderQuantity = modifiedOrderQuantity * lotsize
            params = {
                'appOrderID': appOrderID,
                'modifiedProductType':self.get_reverse_product_type(traded_exchange, modifiedProductType),
                'modifiedOrderType': modifiedOrderType,
                'modifiedOrderQuantity': modifiedOrderQuantity,
                'modifiedDisclosedQuantity': modifiedDisclosedQuantity,
                'modifiedLimitPrice': modifiedLimitPrice,
                'modifiedStopPrice': modifiedStopPrice,
                'modifiedTimeInForce': modifiedTimeInForce,
                'orderUniqueIdentifier': orderUniqueIdentifier
            }

            if not self.isInvestorClient:
                params['clientID'] = clientID

            response = self._put('order.modify', json.dumps(params), proxies=proxy_config, auth=proxy_auth)
            response['AppOrderID'] = response['result']['AppOrderID']
            return response
        except Exception as e:
            self.logiifl(f"(Exception: {e}) with message {response.description}")

    def get_trade(self, clientID=None):
        """Trade book returns clients list of all trades executed on clients particular day , that were placed by the user . The
        trade book will display all filled and partially filled orders. """
        response = {'description': 'Unknown'}
        try:
            params = {}
            if not self.isInvestorClient:
                params['clientID'] = clientID
            response = self._get('trades', params)
            if 'result' in response:
                for x in response['result']:
                    x['Broker'] = 'IIFL'
                    x['ProductType'] = self.get_product_type(x['ProductType'])
                    x["OrderStatus"] = x["OrderStatus"].replace('New', 'Pending')
                    x["OrderStatus"] = x["OrderStatus"].replace('Filled', 'Executed')
                    x["OrderStatus"] = x["OrderStatus"].replace('Replaced', 'Modified')
                    x["ClientName"] = self.client_formal_name if self.client_formal_name is not None else "NA"
                return response['result']
        except Exception as e:
            self.logiifl(f"(Exception: {e}) with message {response['description']}")

    # def get_holding(self, clientID=None):
    #     """Holdings API call enable users to check their long term holdings with the broker."""

    #     response = {'description': 'Unknown'}
    #     try:
    #         params = {}
    #         if not self.isInvestorClient:
    #             params['clientID'] = clientID
    #         response = self._get('portfolio.holdings', params)
    #         if ('result' in response and 'RMSHoldings' in response['result']
    #                 and 'Holdings' in response['result']['RMSHoldings']):
    #             for x, y in response['result']['RMSHoldings']['Holdings'].items():
    #                 response['result']['RMSHoldings']['Holdings'][x]['Broker'] = 'IIFL'
    #                 response['result']['RMSHoldings']['Holdings'][x]['ClientName'] = self.client_formal_name
    #         return response['result']['RMSHoldings']
    #     except Exception as e:
    #         self.logiifl(f"(Exception: {e}) with message {response['description']}")



    def get_holding(self, clientID=None):
        """Holdings API call enables users to check their long-term holdings with the broker."""

        response = {'description': 'Unknown'}
        try:
            params = {}
            if not self.isInvestorClient:
                params['clientID'] = clientID
            response = self._get('portfolio.holdings', params)

            if ('result' in response and 'RMSHoldings' in response['result']
                    and 'Holdings' in response['result']['RMSHoldings']):

                holdings_data = response['result']['RMSHoldings']['Holdings']

                for x in holdings_data:
                    holdings_data[x]['Broker'] = 'IIFL'
                    holdings_data[x]['ClientName'] = self.client_formal_name

                # Try fetching positions
                try:
                    # positions_resp = self._get('portfolio.positions', params)
                    positions_resp = self._get('portfolio.positions', params)
                    net_positions = positions_resp.get("result", {}).get("NetPosition", [])
                except Exception as e:
                    print(f"[WARNING] Failed to fetch positions: {e}")
                    net_positions = []

                net_qty_map = {}
                for pos in net_positions:
                    symbol = pos.get("TradingSymbol")
                    qty_raw = pos.get("NetQty", 0)
                    try:
                        qty = int(qty_raw)
                        if qty < 0:
                            net_qty_map[symbol] = qty
                    except (ValueError, TypeError):
                        print(f"[WARNING] Skipping invalid position qty for {symbol}: {qty_raw}")

                for hld in holdings_data.values():
                    symbol = hld.get("ScripName") or hld.get("TradingSymbol")
                    if symbol in net_qty_map:
                        qty_raw = hld.get("HoldingQuantity", 0)
                        try:
                            hld_qty = int(qty_raw)
                        except (ValueError, TypeError):
                            hld_qty = 0
                        adjusted_qty = hld_qty + net_qty_map[symbol]
                        hld["HoldingQuantity"] = adjusted_qty
                        print(f"[DEBUG] Adjusted Holding for {symbol}: Original={hld_qty}, NetPos={net_qty_map[symbol]}, Final={adjusted_qty}")

                return response['result']['RMSHoldings']

        except Exception as e:
            self.logiifl(f"(Exception: {e}) with message {response.get('description', 'No Description')}")

    def get_position_daywise(self, clientID=None, **kwargs):
        """The positions API returns positions by day, which is clients snapshot of the buying and selling activity for
        that particular day."""
        response = {'description': 'Unknown'}
        try:
            params = {'dayOrNet': 'DayWise'}
            if not self.isInvestorClient:
                params['clientID'] = clientID

            response = self._get('portfolio.positions', params)
            if 'result' in response:
                for x in response['result']['positionList']:
                    x['Broker'] = 'IIFL'
            return response['result']['positionList']
        except Exception as e:
            self.logiifl(f"(Exception: {e}) with message {response['description']}")

    # def get_position_netwise(self, clientID=None):
    #     # from ltpdata.views import Ltp_with_scripcode, ltp
    #     """The positions API positions by net. Net is the actual, current net position portfolio."""
    #     global unrealizedMTM
    #     response = {'description': 'Unknown'}
    #     try:
    #         params = {'dayOrNet': 'NetWise'}
    #         if not self.isInvestorClient:
    #             params['clientID'] = clientID
    #         response = self._get('portfolio.positions', params)
    #         profile = self.get_profile()
    #         # if 'result' in response:
    #
    #
    #         if 'result' in response:
    #             # if response['action'] == 'Buy':
    #             print("response", response)
    #             buy_quantity = response.get('OpenBuyQuantity')
   
    #             # elif response['action'] == 'Sell':
    #             sell_quantity = int(response['OpenSellQuantity'])
    #
    #             buy_avg_price = float(response['BuyAmount'] / float(response['OpenBuyQuantity']) if float(
    #                 response['OpenBuyQuantity']) != 0 else "0")

    #             sell_avg_price = float(response['SellAmount'] / float(response['OpenSellQuantity']) if float(
    #                 response['OpenSellQuantity']) != 0 else "0")
    #             print("Sell Avg Price: ", sell_avg_price)
    #
    #             if buy_avg_price >= 0 and sell_avg_price >= 0:
  
    #                 if buy_quantity == sell_quantity:

    #                     realized_mtm = (sell_avg_price - buy_avg_price) * buy_quantity
    #                     unrealizedMTM = 0
    #                 elif buy_quantity > sell_quantity:

    #                     realized_mtm = (sell_avg_price - buy_avg_price) * sell_quantity
    #                     unrealizedMTM = (sell_avg_price - buy_avg_price) * (buy_quantity - sell_quantity)
    #                 else:  # buy_quantity < sell_quantity
    #                     realized_mtm = (sell_avg_price - buy_avg_price) * buy_quantity
    #                     unrealizedMTM = (sell_avg_price - buy_avg_price) * (sell_quantity - buy_quantity)
    #                     print("Realized MTM: ", realized_mtm)
    #
    #             else:
    #                 realized_mtm = 0  # Prevent calculation issues
    #
    #
    #             for x in response['result']['positionList']:
    #                 x['Broker'] = 'IIFL'
    #                 x['ClientName'] = profile['result']['ClientName']
    #                 x['ProductType'] = self.get_product_type(x['ProductType'])
    #                 # x['Quantity'] = x.get('Quantity')
    #                 # print("quantity_iffl", x['Quantity'])
    #                 x['UnrealizedMTM'] = unrealizedMTM
    #                 x['RealizedMTM'] = realized_mtm
    #                 # res = Ltp_with_scripcode(scripcodes =[{x['ExchangeSegment']: x['ExchangeInstrumentId']}])
    #                 # ltpres = ltp(res)
    #                 # print(ltpres)
    #         return response['result']['positionList']
    #     except Exception as e:
    #         self.logiifl(f"(Exception: {e}) with message {response['description']}")

    def get_position_netwise(self, clientID=None, **kwargs):
        """The positions API positions by net. Net is the actual, current net position portfolio."""
        response = {'description': 'Unknown'}
        unrealized_mtm= 0        
        try:
            params = {'dayOrNet': 'NetWise'}
            if not self.isInvestorClient:
                params['clientID'] = clientID

            response = self._get('portfolio.positions', params)
            profile = self.get_profile()

            if 'result' in response:                
                for x in response['result']['positionList']:
                    # Extract values from each position, not from response directly
                    buy_quantity = int(x.get('OpenBuyQuantity', 0))
                    sell_quantity = int(x.get('OpenSellQuantity', 0))
                    LTP = float(x.get('LTP', 0))
                   
                    # Avoid division by zero errors
                    buy_avg_price = float(x['BuyAmount']) / buy_quantity if buy_quantity != 0 else 0.0
                    sell_avg_price = float(x['SellAmount']) / sell_quantity if sell_quantity != 0 else 0.0

                    

                    # symbol = x['symbol'].replace(" EQ", "") if " EQ" in x['symbol'] else x['symbol']
                    # scrip_code = x['symboltoken']
                    # sql = f"""select LotSize from Scripbook where Scripcode={scrip_code} and name like '%{symbol}%';"""
                   
                    #
                    # with create_engine(f'sqlite:///{BASE_DIR / "db.sqlite3"}').connect() as connection:
                    #     result = connection.execute(text(sql)).scalar()
                    #
                    #     LotSize = result if result else None
                    #     # cache.set(cache_key, response, timeout=60 * 60)                   

                    # Compute MTM values
                    if buy_avg_price >= 0 and sell_avg_price >= 0:
                        if buy_quantity == sell_quantity:
                            realized_mtm = (sell_avg_price - buy_avg_price) * buy_quantity
                            unrealizedMTM = 0
                        elif buy_quantity > 0 and sell_quantity == 0:
                            realized_mtm = 0
                            unrealizedMTM = (buy_quantity * LTP) - (buy_quantity * buy_avg_price)
                        elif buy_quantity == 0 and sell_quantity > 0:
                            realized_mtm = 0
                            unrealizedMTM = (sell_quantity * LTP) - (sell_quantity * sell_avg_price)
                        elif buy_quantity > sell_quantity > 0:
                            realized_mtm = (sell_avg_price - buy_avg_price) * sell_quantity
                            unrealizedMTM = (buy_quantity * LTP) - (buy_quantity * buy_avg_price)
                            # unrealizedMTM = (buy_avg_price - sell_avg_price) * (buy_quantity - sell_quantity)
                        else:  # buy_quantity < sell_quantity
                            realized_mtm = (sell_avg_price - buy_avg_price) * buy_quantity
                            unrealizedMTM = (sell_avg_price - buy_avg_price) * (sell_quantity - buy_quantity)
                    else:
                        realized_mtm = 0
                        unrealized_mtm = 0

                    #print(f"Realized MTM: {realized_mtm}, Unrealized MTM: {unrealized_mtm}")

                    # Update position details
                    x["LotSize"] = int(x.get('Marketlot', 1))
                    x['Broker'] = 'IIFL'
                    x['ClientName'] = profile['result']['ClientName']
                    x['ProductType'] = self.get_product_type(x['ProductType'])
                    x['UnrealizedMTM'] = unrealized_mtm
                    x['RealizedMTM'] = realized_mtm

                return response['result']['positionList']

        except Exception as e:
            self.logiifl(f"(Exception: {e}) with message {response['description']}")

    def get_product_type(self, x: str) -> str:
        product_mapping = {
            'MIS': 'INTRADAY',
            'NRML': 'DELIVERY',
            'CNC': 'DELIVERY',
        }
        return product_mapping.get(x, x)

    def get_reverse_product_type(self, exchangeType: str, productType: str) -> str:
        product_mapping = {
            'INTRADAY': 'MIS',
            'DELIVERY': 'CNC' if exchangeType in ('NSECM', 'BSECM') else 'NRML'
        }
        return product_mapping.get(productType, productType)

    def convert_positions(self, exchangeSegment, exchangeInstrumentID, targetQty, isDayWise,
                     oldProductType, newProductType, clientID=None):
        """
        Convert position API: Converts open positions between NRML and MIS or vice versa.
        Requires sufficient margin/funds in the account.
        """
        response = {'description': 'Unknown'}

        try:
            # Update product types
            if oldProductType.upper() == "INTRADAY":
                oldProductType = "MIS"
            elif oldProductType.upper() == "DELIVERY":
                oldProductType = "NRML"

            if newProductType.upper() == "INTRADAY":
                newProductType = "MIS"
            elif newProductType.upper() == "DELIVERY":
                newProductType = "NRML"

            # Modify exchange segment
            if exchangeSegment.upper() in ["NSE", "BSE"]:
                exchangeSegment = exchangeSegment.upper() + "CM"

            params = {
                "exchangeSegment": exchangeSegment,
                "exchangeInstrumentID": exchangeInstrumentID,
                "targetQty": targetQty,
                "isDayWise": True,
                "oldProductType": oldProductType,
                "newProductType": newProductType,
                "statisticsLevel": "ParentLevel",
                "isInterOpPosition": True
            }

            if not self.isInvestorClient and clientID:
                params["clientID"] = clientID

            self.logiifl(f"Sending convert_position payload → {params}")
            response = self._put('portfolio.positions.convert', json.dumps(params))
            self.logiifl(f"Received response → {response}")
            return response

        except Exception as e:
            self.logiifl(f"Exception in convert_position: {e} | Last message: {response.get('description')}")
            return {
                "status": "failed",
                "message": str(e)
            }



    def cancel_order(self, appOrderID, orderUniqueIdentifier, clientID=None,  proxy_config=None, proxy_auth=None, **kwargs):
        """This API can be called to cancel any open order of the user by providing correct appOrderID matching with
        the chosen open order to cancel. """
        response = {'description': 'Unknown'}
        try:
            params = {'appOrderID': int(appOrderID), 'orderUniqueIdentifier': orderUniqueIdentifier}
            if not self.isInvestorClient:
                params['clientID'] = clientID
            response = self._delete('order.cancel', params, proxies=proxy_config, auth=proxy_auth)
            return response
        except Exception as e:
            self.logiifl(f"(Exception: {e}) with message {response['description']}")

    def cancelall_order(self, exchangeSegment, exchangeInstrumentID,  proxy_config=None, proxy_auth=None,):
        """This API can be called to cancel all open order of the user by providing exchange segment and exchange instrument ID """
        response = {'description': 'Unknown'}
        try:
            params = {"exchangeSegment": exchangeSegment, "exchangeInstrumentID": exchangeInstrumentID}
            if not self.isInvestorClient:
                params['clientID'] = self.userID
            response = self._post('order.cancelall', json.dumps(params), proxies=proxy_config, auth=proxy_auth)
            return response
        except Exception as e:
            self.logiifl(f"(Exception: {e}) with message {response['description']}")

    def place_cover_order(self, exchangeSegment, exchangeInstrumentID, orderSide, orderType, orderQuantity,
                          disclosedQuantity,
                          limitPrice, stopPrice, orderUniqueIdentifier, clientID=None):
        """A Cover Order is an advance intraday order that is accompanied by clients compulsory Stop Loss Order. This helps
        users to minimize their losses by safeguarding themselves from unexpected market movements. A Cover Order
        offers high leverage and is available in Equity Cash, Equity F&O, Commodity F&O and Currency F&O segments. It
        has 2 orders embedded in itself, they are Limit/Market Order Stop Loss Order """
        response = {'description': 'Unknown'}
        try:

            params = {'exchangeSegment': exchangeSegment, 'exchangeInstrumentID': exchangeInstrumentID,
                      'orderSide': orderSide, "orderType": orderType, 'orderQuantity': orderQuantity,
                      'disclosedQuantity': disclosedQuantity,
                      'limitPrice': limitPrice, 'stopPrice': stopPrice, 'orderUniqueIdentifier': orderUniqueIdentifier}
            if not self.isInvestorClient:
                params['clientID'] = clientID
            response = self._post('order.place.cover', json.dumps(params))
            return response
        except Exception as e:
            self.logiifl(f"(Exception: {e}) with message {response['description']}")

    def exit_cover_order(self, appOrderID, clientID=None):
        """Exit Cover API is clients functionality to enable user to easily exit an open stoploss order by converting it
        into Exit order. """
        response = {'description': 'Unknown'}
        try:

            params = {'appOrderID': appOrderID}
            if not self.isInvestorClient:
                params['clientID'] = clientID
            response = self._put('order.exit.cover', json.dumps(params))
            return response
        except Exception as e:
            self.logiifl(f"(Exception: {e}) with message {response['description']}")

    def squareoff_position(self, exchangeSegment, exchangeInstrumentID, productType, squareoffMode,
                           positionSquareOffQuantityType, squareOffQtyValue, blockOrderSending, cancelOrders,
                           clientID=None):
        """User can request square off to close all his positions in Equities, Futures and Option. Users are advised
        to use this request with caution if one has short term holdings. """
        response = {'description': 'Unknown'}
        try:

            params = {'exchangeSegment': exchangeSegment, 'exchangeInstrumentID': exchangeInstrumentID,
                      'productType': productType, 'squareoffMode': squareoffMode,
                      'positionSquareOffQuantityType': positionSquareOffQuantityType,
                      'squareOffQtyValue': squareOffQtyValue, 'blockOrderSending': blockOrderSending,
                      'cancelOrders': cancelOrders
                      }
            if not self.isInvestorClient:
                params['clientID'] = clientID
            response = self._put('portfolio.squareoff', json.dumps(params))
            return response
        except Exception as e:
            self.logiifl(f"(Exception: {e}) with message {response['description']}")

    def get_order_history(self, appOrderID, clientID=None):
        """Order history will provide particular order trail chain. This indicate the particular order & its state
        changes. i.e.Pending New to New, New to PartiallyFilled, PartiallyFilled, PartiallyFilled & PartiallyFilled
        to Filled etc """
        response = {'description': 'Unknown'}
        try:
            params = {'appOrderID': appOrderID}
            if not self.isInvestorClient:
                params['clientID'] = clientID
            response = self._get('order.history', params)
            return response
        except Exception as e:
            self.logiifl(f"(Exception: {e}) with message {response['description']}")

    def interactive_logout(self, clientID=None):
        """This call invalidates the session token and destroys the API session. After this, the user should go
        through login flow again and extract session token from login response before further activities. """
        response = {'description': 'Unknown'}
        try:
            params = {}
            if not self.isInvestorClient:
                params['clientID'] = clientID
            response = self._delete('user.logout', params)
            return response
        except Exception as e:
            self.logiifl(f"(Exception: {e}) with message {response['description']}")

    ########################################################################################################
    # Common Methods
    ########################################################################################################

    def _get(self, route, params=None):
        """Alias for sending clients GET request."""
        return self._request(route, "GET", params)

    def _post(self, route, params=None, proxies=None, auth=None):
        """Alias for sending clients POST request."""
        return self._request(route, "POST", params, proxies=proxies, auth=auth)

    def _put(self, route, params=None, proxies=None, auth=None):
        """Alias for sending clients PUT request."""
        return self._request(route, "PUT", params, proxies=proxies, auth=auth)

    def _delete(self, route, params=None,proxies=None, auth=None):
        """Alias for sending clients DELETE request."""
        return self._request(route, "DELETE", params, proxies=proxies, auth=auth)

    def _request(self, route, method, parameters=None, proxies=None, auth=None):
        """Make an HTTP request using proxy only for order routes (place/squareoff/modify/cancel)."""
        import requests
        from requests.exceptions import ProxyError, ConnectTimeout, ReadTimeout
        from urllib.parse import urlparse
        import json

        params = parameters if parameters else {}

        # Build URL
        uri = self._routes[route].format(params)
        url = urljoin(self.connectionString, uri)
        headers = {}

        if "HostLookUp" in uri:
            headers.update({'Content-Type': 'application/json'})
            url = urljoin(self._default_root_uri, uri)

        if self.token:
            headers.update({'Content-Type': 'application/json', 'Authorization': self.token})

        # Proxy should only be used for these routes
        proxy_required_routes = ["place", "squareoff", "modify", "cancel"]
        use_proxy = any(word in route.lower() for word in proxy_required_routes)

        try:
            try:
                # Use proxy only if route is order-related
                if use_proxy and proxies:
                    r = self.__session.request(
                        method,
                        url,
                        data=params if method in ["POST", "PUT"] else None,
                        params=params if method in ["GET", "DELETE"] else None,
                        headers=headers,
                        verify=not self.disable_ssl,
                        proxies=proxies,
                        auth=auth,
                        timeout=self.timeout,
                        allow_redirects=True
                    )
                else:
                    # For all other routes or if no proxy
                    r = self.__session.request(
                        method,
                        url,
                        data=params if method in ["POST", "PUT"] else None,
                        params=params if method in ["GET", "DELETE"] else None,
                        headers=headers,
                        verify=not self.disable_ssl,
                        timeout=self.timeout,
                        allow_redirects=True
                    )

            except (ProxyError, ConnectTimeout, ReadTimeout) as proxy_exc:
                print(f"[IIFL] Proxy failed for {route}: {proxy_exc}")
                return {"status": "error", "message": f"Proxy Error: {str(proxy_exc)}"}

            # Log IP used for order routes only
            try:
                if use_proxy:
                    if proxies:
                        proxy_url = proxies.get("http") or proxies.get("https")
                        if proxy_url:
                            parsed = urlparse(proxy_url)
                            print(f"[IIFL] Order placed using proxy IP: {parsed.hostname}")
                    else:
                        conn = getattr(r.raw, 'connection', None)
                        sock = getattr(conn, 'sock', None)
                        if sock:
                            print(f"[IIFL] Order placed using direct IP: {sock.getsockname()[0]}")
                        else:
                            print("[IIFL] Could not retrieve IP address (no socket found)")
            except Exception as ip_err:
                pass
            self._el_time = r.elapsed.total_seconds()
            return r

        except Exception as e:
            print(f"[IIFL] Request error: {e}")
            raise e

        if self.debug:
            print(f"JsonResponse: {r.status_code} {r.content}")

        # Handle response
        content_type = r.headers.get("content-type", "").lower()
        if "json" in content_type:
            try:
                data = json.loads(r.content.decode("utf8"))
            except ValueError:
                raise Exception(f"Couldn't parse JSON response: {r.content}")

            if data.get("type") == "error":
                desc = data.get("description", "")
                if desc in ["Invalid Token", "Bad Request"]:
                    raise Exception(desc)
            return data

        else:
            raise Exception(f"Unknown Content-Type ({content_type}) with response: {r.content}")

    def get_order_status(self, appOrderID, clientID=None):
        """Order history will provide particular order trail chain. This indicate the particular order & its state
        changes. i.e.Pending New to New, New to PartiallyFilled, PartiallyFilled, PartiallyFilled & PartiallyFilled
        to Filled etc """
        response = {'description': 'Unknown'}
        try:
            params = {'appOrderID': appOrderID}
            if not self.isInvestorClient:
                params['clientID'] = clientID
            response = self._get('order.history', params)
            if response['result'] is not None:
                filled_orders = [
                {
                    'AppOrderID': order['AppOrderID'],
                    'OrderAverageTradedPrice': order['OrderAverageTradedPrice'],
                    'OrderStatus': order['OrderStatus']
                }
                for order in response['result']
                if order['OrderStatus'] == 'Filled'
            ]
            return filled_orders
        except Exception as e:
            print('In Exception')
            self.logiifl(f"(Exception: {e}) with message {response['description']}")

    def get_order_status_v2(self, orderId, clientId):
        params = {
            "appOrderID": orderId
        }
        response = self._get('order.history', params)
        if response['result'] is not None:
            orders_with_average_price = [order for order in response['result'] if order['OrderAverageTradedPrice'] != '']

            if orders_with_average_price:
                latest_order = max(orders_with_average_price, key=lambda x: x['LastUpdateDateTime'])
                return [{
                    'AppOrderID': latest_order['AppOrderID'],
                    'price': latest_order['OrderAverageTradedPrice'],
                    'OrderStatus': latest_order['OrderStatus']
                }]

        return []
    
    def get_quantity_of_stock(self, scripcode, exchange, **kwargs):
        response = {'description': 'Unknown'}
        quantity = 0
        try:
            params = {'dayOrNet': 'NetWise'}
            if not self.isInvestorClient:
                params['clientID'] = self.client_code
            response = self._get('portfolio.positions', params)
            if 'result' in response:
                for position in response['result']['positionList']:
                    if position.get('ExchangeInstrumentId') == scripcode:
                        quantity += int(position.get('Quantity', 0))
        except:
            pass
        try:           
            holding_response = self._get('portfolio.holdings', {})

            if 'result' in holding_response and 'RMSHoldings' in holding_response['result']:
                holdings = holding_response['result']['RMSHoldings']['Holdings']
            for holding in holdings.values():
                if exchange == 'NSE' and holding.get('ExchangeNSEInstrumentId') == scripcode:
                    quantity += holding.get('HoldingQuantity', 0)
                elif exchange == 'BSE' and holding.get('ExchangeBSEInstrumentId') == scripcode:
                    quantity += holding.get('HoldingQuantity', 0)
        except:
            pass
    
        return {
            'quantity' : quantity,
            'client_code': self.client_code,
            'client_formal_name' : self.client_formal_name,
            'broker' : self.Broker,
        }