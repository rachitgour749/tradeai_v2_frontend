"""
    Connect.py

    API wrapper for XTS Connect REST APIs.

    :copyright:
    :license: see LICENSE for details.
"""

import json

from urllib.parse import urljoin

import requests

from Brokers.CliDeps.XTSException import XTSDataException, XTSTokenException, XTSInputException
from Brokers.CliDeps import log_response
import traceback
import logging
import datetime
from sqlalchemy import create_engine, text
from TTTFEPS.settings import BASE_DIR

logger = logging.getLogger(__name__)

class XTSCommon:
    """
    Base variables class
    """

    def __init__(self, token=None, userID=None, isInvestorClient=None):
        self.token = token
        self.userID = userID
        self.isInvestorClient = isInvestorClient


class SMCClient(XTSCommon):
    _default_root_uri = 'https://tradex.smcindiaonline.com/interactive'
    _default_login_uri = _default_root_uri + "/user/session"
    _default_timeout = 7  # In seconds

    # SSL Flag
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

    # URIs to various calls
    _routes = {
        # Interactive API endpoints
        "interactive.prefix": "interactive",
        "user.login": "/interactive/user/session",
        "user.logout": "/interactive/user/session",
        "user.profile": "/interactive/user/profile",
        "user.balance": "/interactive/user/balance",

        "orders": "/interactive/orders",
        "trades": "/interactive/orders/trades",
        "order.status": "/interactive/orders",
        "order.place": "/interactive/orders",
        "order.place.cover": "/interactive/orders/cover",
        "order.exit.cover": "/interactive/orders/cover",
        "order.modify": "/interactive/orders",
        "order.cancel": "/interactive/orders",
        "order.cancelall": "/interactive/orders/cancelall",
        "order.history": "/interactive/orders",

        "portfolio.positions": "/interactive/portfolio/positions",
        "portfolio.holdings": "/interactive/portfolio/holdings",
        "portfolio.positions.convert": "/interactive/portfolio/positions/convert",
        "portfolio.squareoff": "/interactive/portfolio/squareoff",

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

        self.debug = debug
        self.apiKey = apiKey
        self.secretKey = secretKey
        self.source = source
        self.disable_ssl = disable_ssl
        self.root = root or self._default_root_uri
        self.timeout = timeout or self._default_timeout
        self.client_code = client_code
        self.client_formal_name = None
        self.Broker = "SMC"
        self.email = email
        self._el_time = 0
        super().__init__()

        if pool:
            self.reqsession = requests.Session()
            reqadapter = requests.adapters.HTTPAdapter(**pool)
            self.reqsession.mount("https://", reqadapter)
        else:
            self.reqsession = requests

        # disable requests SSL warning
        requests.packages.urllib3.disable_warnings()

    def _set_common_variables(self, access_token, isInvestorClient):
        """Set the `access_token` received after clients successful authentication."""
        super().__init__(access_token, isInvestorClient)

    def _login_url(self):
        """Get the remote login url to which clients user should be redirected to initiate the login flow."""
        return self._default_login_uri

    def get_elapsed_time(self):
        return {"SMC": self._el_time}

    def client_login(self):
        """Send the login url to which clients user should receive the token."""
        response = {'description': 'Unknown'}

        try:
            params = {
                "appKey": self.apiKey,
                "secretKey": self.secretKey,
                "source": self.source
            }
            response = self._post("user.login", params)
            if response['type'] != 'error' and "token" in response['result']:
                self._set_common_variables(response['result']['token'],
                                           response['result']['isInvestorClient'])
                self.get_profile()
                log_str = f"Logged in!! ({response['result']['clientCodes']})"
            else:
                log_str = f"Login Failed!! ({response['description']})"
            # log_response(f"SMC: {self.client_code} Logged in!!")
            self.logsmc(log_str)
            return response
        except Exception as e:
            trcbk = traceback.format_exc()
            logger.warning(f'{trcbk} - {datetime.datetime.now()}')
            self.logsmc(f"(Exception: {e}) with message {response['description']}")

    def logsmc(self, msg):
        log_response(f"SMC: {self.client_code} {msg}")

    def order_book(self, clientID=None):
        """Request Order book gives states of all the orders placed by an user"""
        response = {'description': 'Unknown'}

        try:
            params = {}
            if not self.isInvestorClient:
                params['clientID'] = clientID
            response = self._get("order.status", params)
            if 'result' in response:
                for x in response['result']:
                    x['Broker'] = 'SMC'
                    x['ProductType'] = self.get_product_type(x['ProductType'])
                    x["OrderStatus"] = x["OrderStatus"].replace('New', 'Pending')
                    x["OrderStatus"] = x["OrderStatus"].replace('Filled', 'Executed')
                    x["OrderStatus"] = x["OrderStatus"].replace('Replaced', 'Modified')
                    x["ClientName"] = self.client_formal_name
            else:
                return response['description']
            return response['result']
        except Exception as e:
            self.logsmc(f"(Exception: {e}) with message {response['description']}")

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
                    clientID=None, proxy_config=None, proxy_auth=None, **kwargs
                    ):
        """To place an order"""
        log_response(f"Place Requested : {clientID}")
        response = {'description': 'Unknown'}

        try:
            lotsize = kwargs.get('lotsize', 1)

            # new function added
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
                "orderQuantity": orderQuantity * lotsize,
                "limitPrice": limitPrice,
                "stopPrice": stopPrice,
                "orderUniqueIdentifier": orderUniqueIdentifier
            }
            print(params)
            if not self.isInvestorClient:
                params['clientID'] = clientID
            response = self._post('order.place', json.dumps(params), proxies=proxy_config, auth=proxy_auth)
                
            if 'result' in response:
                response['AppOrderID'] = response['result']['AppOrderID']
            return response
        except Exception as e:
            self.logsmc(f"(Exception: {e}) with message {response['description']}")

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
                    clientID=None, **kwargs
                    ):
        """To place an order"""
        log_response(f"Place Requested : {clientID}")
        response = {'description': 'Unknown'}
        try:
            lotsize = self.getLotSize(exchangeInstrumentID)
            if exchangeSegment[-2:] == 'CM':
                productType = 'CNC'
            params = {
                "exchangeSegment": exchangeSegment,
                "exchangeInstrumentID": exchangeInstrumentID,
                "productType": productType,
                "orderType": orderType,
                "orderSide": orderSide,
                "timeInForce": timeInForce,
                "disclosedQuantity": disclosedQuantity,
                "orderQuantity": orderQuantity, #removed lot lotsize
                "limitPrice": limitPrice,
                "stopPrice": stopPrice,
                "orderUniqueIdentifier": orderUniqueIdentifier
            }

            if not self.isInvestorClient:
                params['clientID'] = clientID
            response = self._post('order.place', json.dumps(params))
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
            self.logsmc(f"(Exception: {e}) with message {response['description']}")

    def get_balance(self, clientID=None):
        """Get Balance API call grouped under this category information related to limits on equities, derivative,
        upfront margin, available exposure and other RMS related balances available to the user."""
        response = {'description': 'Unknown'}
        try:
            params = {}
            if not self.isInvestorClient:
                params['clientID'] = clientID
            response = self._get('user.balance', params)
            if response['description'] == 'OK':
                bal = response['result']['BalanceList'][0]['limitObject']['RMSSubLimits']
                bal['Broker'] = 'SMC'
                bal['ClientName'] = self.client_formal_name
                return {clientID: bal}
            else:
                return response['description']
        except Exception as e:
            self.logsmc(f"(Exception: {e}) with message {response['description']}")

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
            if response['description'] == 'OK':
                return True
            else:
                return False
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
                         'ltp' : kwargs.get('ltp', None),
                         'shares_qty' : self.calculate_quantity(available_balance, ltp),
                         'shares_qty_with_invested': self.calculate_quantity_with_invested(net_Available, used_percentage, ltp),
                         'broker' : self.Broker,
                         }
        try:
            params = {}
            if not self.isInvestorClient:
                params['clientID'] = clientID
            response = self._get('user.balance', params)
            print(response)
            if response['description'] == 'OK':
                response_json['margin_utilized'] = round(float(response['result']['BalanceList'][0]['limitObject']['RMSSubLimits']['marginUtilized']), 2)
        except Exception as e:
            print(str(e))
        return response_json
    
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
        
    def calculate_quantity_with_invested(self, avlb_balance, used_percentage, stock_price):
        try:
            import math
            avlb_balance = float(avlb_balance)
            used_percentage = float(used_percentage)
            stock_price = float(stock_price)
            used_amount = avlb_balance
            quantity = used_amount / stock_price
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
                     **kwargs
                     ):
        """The facility to modify your open orders by allowing you to change limit order to market or vice versa,
        change Price or Quantity of the limit open order, change disclosed quantity or stop-loss of any
        open stop loss order. """
        response = {'description': 'Unknown'}
        try:
            appOrderID = int(appOrderID)
            params = {
                'appOrderID': appOrderID,
                'modifiedProductType': modifiedProductType,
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

            response = self._put('order.modify', json.dumps(params))
            response['AppOrderID'] = response['result']['AppOrderID']
            return response
        except Exception as e:
            self.logsmc(f"(Exception: {e}) with message {response['description']}")

    def get_trade(self, clientID=None):
        """Trade book returns clients list of all trades executed on
        clients particular day , that were placed by the user . The
        trade book will display all filled and partially filled orders. """
        response = {'description': 'Unknown'}
        try:
            params = {}
            if not self.isInvestorClient:
                params['clientID'] = clientID
            response = self._get('trades', params)
            if 'result' in response:
                for x in response['result']:
                    x['Broker'] = 'SMC'
                    x['ProductType'] = self.get_product_type(x['ProductType'])
                    x["OrderStatus"] = x["OrderStatus"].replace('New', 'Pending')
                    x["OrderStatus"] = x["OrderStatus"].replace('Filled', 'Executed')
                    x["OrderStatus"] = x["OrderStatus"].replace('Replaced', 'Modified')
                    x["ClientName"] = self.client_formal_name if self.client_formal_name is not None else "NA"
            return response['result']
        except Exception as e:
            self.logsmc(f"(Exception: {e}) with message {response['description']}")

    def get_holding(self, clientID=None):
        """Holdings API call enable users to check their long term holdings with the broker."""
        response = {'description': 'Unknown'}
        try:
            params = {}
            if not self.isInvestorClient:
                params['clientID'] = clientID

            response = self._get('portfolio.holdings', params)
            if ('result' in response and 'RMSHoldings' in response['result']
                    and 'Holdings' in response['result']['RMSHoldings']):
                for x, y in response['result']['RMSHoldings']['Holdings'].items():
                    response['result']['RMSHoldings']['Holdings'][x]['Broker'] = 'SMC'
                    response['result']['RMSHoldings']['Holdings'][x]['ClientName'] = self.client_formal_name
            return response['result']['RMSHoldings']
        except Exception as e:
            self.logsmc(f"(Exception: {e}) with message {response['description']}")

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
                    x['Broker'] = 'SMC'
            return response['result']['positionList']
        except Exception as e:
            self.logsmc(f"(Exception: {e}) with message {response['description']}")

    def get_position_netwise(self, clientID=None, **kwargs):
        """The positions API positions by net. Net is the actual, current net position portfolio."""
        response = {'description': 'Unknown'}
        try:
            params = {'dayOrNet': 'NetWise'}
            if not self.isInvestorClient:
                params['clientID'] = clientID
            response = self._get('portfolio.positions', params)
            profile = self.get_profile()
            if 'result' in response:
                for x in response['result']['positionList']:
                    x['Broker'] = 'SMC'
                    x['ClientName'] = profile['result']['ClientName']
                    x['ProductType'] = self.get_product_type(x['ProductType'])
            return response['result']['positionList']
        except Exception as e:
            self.logsmc(f"(Exception: {e}) with message {response['description']}")

    def get_product_type(self, x)->str:
        if x == 'MIS':
            return 'INTRADAY'
        elif x == 'NRML':
            return 'NORMAL'
        else:
            return x
        
    def convert_position(self, exchangeSegment, exchangeInstrumentID, targetQty, isDayWise, oldProductType,
                         newProductType, clientID=None):
        """Convert position API, enable users to convert their open positions from NRML intra-day to Short term MIS or
        vice versa, provided that there is sufficient margin or funds in the account to effect such conversion """
        response = {'description': 'Unknown'}
        try:
            params = {
                'exchangeSegment': exchangeSegment,
                'exchangeInstrumentID': exchangeInstrumentID,
                'targetQty': targetQty,
                'isDayWise': isDayWise,
                'oldProductType': oldProductType,
                'newProductType': newProductType
            }
            if not self.isInvestorClient:
                params['clientID'] = clientID
            response = self._put('portfolio.positions.convert', json.dumps(params))
            return response
        except Exception as e:
            self.logsmc(f"(Exception: {e}) with message {response['description']}")

    def cancel_order(self, appOrderID, orderUniqueIdentifier, clientID=None, **kwargs):
        """This API can be called to cancel any open order of the user by
        providing correct appOrderID matching with
        the chosen open order to cancel. """
        response = {'description': 'Unknown'}
        try:
            params = {'appOrderID': int(appOrderID), 'orderUniqueIdentifier': orderUniqueIdentifier}
            if not self.isInvestorClient:
                params['clientID'] = clientID
            response = self._delete('order.cancel', params)
            return response
        except Exception as e:
            self.logsmc(f"(Exception: {e}) with message {response['description']}")

    def cancelall_order(self, exchangeSegment, exchangeInstrumentID):
        """This API can be called to cancel all open order of the user by providing exchange segment and exchange
        instrument ID"""
        response = {'description': 'Unknown'}
        try:
            params = {"exchangeSegment": exchangeSegment, "exchangeInstrumentID": exchangeInstrumentID}
            if not self.isInvestorClient:
                params['clientID'] = self.userID
            response = self._post('order.cancelall', json.dumps(params))
            return response
        except Exception as e:
            self.logsmc(f"(Exception: {e}) with message {response['description']}")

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
            self.logsmc(f"(Exception: {e}) with message {response['description']}")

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
            self.logsmc(f"(Exception: {e}) with message {response['description']}")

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
            self.logsmc(f"(Exception: {e}) with message {response['description']}")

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
            self.logsmc(f"(Exception: {e}) with message {response['description']}")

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
            self.logsmc(f"(Exception: {e}) with message {response['description']}")

    ########################################################################################################
    # Common Methods
    ########################################################################################################

    def _get(self, route, params=None):
        """Alias for sending clients GET request."""
        return self._request(route, "GET", params)

    def _post(self, route, params=None):
        """Alias for sending clients POST request."""
        return self._request(route, "POST", params)

    def _put(self, route, params=None):
        """Alias for sending clients PUT request."""
        return self._request(route, "PUT", params)

    def _delete(self, route, params=None):
        """Alias for sending clients DELETE request."""
        return self._request(route, "DELETE", params)

    def _request(self, route, method, parameters=None):
        params = parameters if parameters else {}
        uri = self._routes[route].format(params)
        url = urljoin(self.root, uri)
        headers = {}

        if self.token:
            headers.update({'Content-Type': 'application/json', 'Authorization': self.token})
        try:
            r = self.reqsession.request(method,
                                        url,
                                        data=params if method in ["POST", "PUT"] else None,
                                        params=params if method in ["GET", "DELETE"] else None,
                                        headers=headers,
                                        verify=not self.disable_ssl,
                                        timeout=self.timeout)
            self._el_time = r.elapsed.total_seconds()

        except Exception as e:
            raise e

        if self.debug:
            log_response("JsonResponse: {code} {content}".format(code=r.status_code, content=r.content))

        if "json" in r.headers["content-type"]:
            try:
                data = json.loads(r.content.decode("utf8"))
            except ValueError:
                raise XTSDataException(
                    "Couldn'ttt_instance parse the JSON response received from the server: {content}".format(
                        content=r.content))

            # api error
            if data.get("type"):

                if r.status_code == 400 and data["type"] == "error" and data["description"] == "Invalid Token":
                    raise XTSTokenException(data["description"])

                if r.status_code == 400 and data["type"] == "error" and data["description"] == "Bad Request":
                    message = "Description: " + data["description"] + " errors: " + str(data['result']["errors"])
                    raise XTSInputException(str(message))

            return data
        else:
            raise XTSDataException("Unknown Content-Type ({content_type}) with response: ({content})".format(
                content_type=r.headers["content-type"],
                content=r.content))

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