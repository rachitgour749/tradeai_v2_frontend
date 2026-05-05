import pyotp
from six.moves.urllib.parse import urljoin
from urllib.parse import urlparse, parse_qs
from Brokers.CliDeps import log_response

import requests
import json
from base64 import urlsafe_b64encode
import urllib.parse
from Cryptodome.Cipher import AES
from cryptography.hazmat.backends import default_backend
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
import base64
from .transformer import FromSHAREKHAN, ToSHAREKHAN

requests.packages.urllib3.disable_warnings()


class SharekhanConnect:
    _rootUrl = "https://api.sharekhan.com"
    _login_url = "https://api.sharekhan.com/skapi/auth/login.html"
    _routes = {
        "api.access.token": "/skapi/services/access/token",
        "api.fund.details": "/skapi/services/limitstmt/{exchange}/{customerId}",
        "api.order.place": "/skapi/services/orders",
        "api.order.modify": "/skapi/services/orders",
        "api.order.cancel": "/skapi/services/orders",
        "api.reports.day": "/skapi/services/reports/{customerId}",
        "api.trades": "/skapi/services/trades/{customerId}",
        "api.reports.exchange": "/skapi/services/reports/{exchange}/{customerId}/{orderId}",
        "api.reports.exchange.trades": "/skapi/services/orders/{exchange}/{customerId}/{orderId}/trades",
        "api.holdings": "/skapi/services/holdings/{customerId}",
        "api.master": "/skapi/services/master/{exchange}",
        "api.historical.data": "/skapi/services/historical/{exchange}/{scripcode}/{interval}"
    }
    accept = "application/json"

    def __init__(self, apiKey=None, secretKey=None,
                 totp=None, client_code=None, password=None, **kwargs):
        self.client_name = None
        self.refreshToken = None
        self.debug = False  # turn it one manually if needed
        self.api_key = apiKey
        self.session_expiry_hook = None
        self.disable_ssl = False
        self.access_token = None
        self.refresh_token = None
        self.feed_token = None
        self.userId = None
        self.proxies = {}
        self.timeout = 7
        self.Authorization = None
        self.privateKey = apiKey
        self.accept = self.accept
        self.reqsession = requests
        self._secret_key = secretKey
        self._totp = totp
        self._loginuserid = str(client_code)
        self._pswd = password
        self.root = self._rootUrl
        self.Broker = "SHAREKHAN"
        self._versionid = "1005"
        self._state = "12345"
        self._el_time = 0

    def logskhan(self, msg):
        log_response(f"SKHAN: {self.client_name} {msg}")

    def client_login(self):
        headers = {
            "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10.15; rv:121.0) Gecko/20100101 Firefox/121.0",
            "Accept": "*/*",
            "Accept-Language": "en-US,en;q=0.5",
            "Accept-Encoding": "gzip, deflate, br",
            "Content-Type": "application/json",
            "Connection": "keep-alive",
            "Host": "api.sharekhan.com"
        }
        d = {"loginId": self._loginuserid, "membershipPwd": self._pswd, "apiKey": self.api_key,
             "vendorKey": "", "userId": "", "versionId": self._versionid, "state": self._state,
             "isLoginAfterActivation": "0"}
        uri = f"{self._login_url}?api_key={self.api_key}&vendor_key=&state={self._state}&version_id={self._versionid}"
        http_session = requests.Session()
        http_session.get(url=uri, headers=headers)
        response = http_session.post(url='https://api.sharekhan.com/skapi/auth/login/',
                                     json=d, allow_redirects=True).json()
        reqs = str(response['requestSessionId'])
        totp = pyotp.TOTP(self._totp).now()
        otppayload = {"loginId": self._loginuserid, "apiKey": self.api_key,
                      "vendorKey": "", "userId": "", "versionId": self._versionid,
                      "state": self._state, "otp": "", "totp": totp,
                      "validateBy": "TOTP", "requestSessionId": reqs}
        r = http_session.post(url="https://api.sharekhan.com/skapi/auth/verifyOTP", json=otppayload).json()
        if r["status"] == 1:
            uri = r['responseUrl']
            parsed_url = urlparse(uri)
            query_params = parse_qs(parsed_url.query)
            request_token = query_params.get('request_token', [])[0]
            session = self._generate_session(request_token, self._secret_key)
            a = self.get_access_token(session)
            if a['status'] == 200:
                self.client_name = a['data']['fullName']
                self.access_token = a['data']['token']
                self.logskhan(f"Login Successful")
                return FromSHAREKHAN.login(a, userid=self._loginuserid, client_formal_name=self.client_name)
        else:
            print(r)

    def _request(self, route, method, parameters=None):
        params = parameters.copy() if parameters else {}
        uri = self._routes[route].format(**params)
        url = urljoin(self.root, uri)
        headers = {
            "api-key": self.privateKey,
            "access-token": self.access_token,
            "Content-type": self.accept
        }
        if self.access_token:
            auth_header = self.access_token
            headers["Authorization"] = "{}".format(auth_header)

        try:
            r = requests.request(method,
                                 url,
                                 data=json.dumps(params) if method in ["POST", "PUT"] else None,
                                 params=json.dumps(params) if method in ["GET", "DELETE"] else None,
                                 headers=headers,
                                 verify=not self.disable_ssl,
                                 allow_redirects=True,
                                 timeout=self.timeout,
                                 proxies=self.proxies)
            self._el_time = r.elapsed.total_seconds()
        except Exception as e:
            raise e
        if "json" in headers["Content-type"]:
            try:
                data = json.loads(r.content.decode("utf8"))
                if data.get("error_type"):
                    if self.session_expiry_hook and r.status_code == 403 and data["error_type"] == "TokenException":
                        self.session_expiry_hook()
                    raise Exception(data["message"])
            except ValueError:
                raise Exception("Couldn't parse the JSON response received from the server: {content}".format(
                    content=r.content))

            return data
        elif "csv" in headers["Content-type"]:
            return r.content
        else:
            raise Exception("Unknown Content-type ({content_type}) with response: ({content})".format(
                content_type=headers["Content-type"],
                content=r.content))

    def _deleteRequest(self, route, params=None):
        return self._request(route, "DELETE", params)

    def _putRequest(self, route, params=None):
        return self._request(route, "PUT", params)

    def _postRequest(self, route, params=None):
        return self._request(route, "POST", params)

    def _getRequest(self, route, params=None):
        return self._request(route, "GET", params)

    @staticmethod
    def _generate_session(request_token, secret_key):

        key = secret_key.encode('utf-8')
        iv = base64.b64decode("AAAAAAAAAAAAAAAAAAAAAA==")

        def encryptAPIString(plaintext):
            raw = plaintext.encode('utf-8')
            encryptor = Cipher(algorithms.AES(key), modes.GCM(initialization_vector=iv), default_backend()).encryptor()
            ciphertext = encryptor.update(raw) + encryptor.finalize()
            return base64UrlEncode(ciphertext + encryptor.tag).decode()

        def base64UrlEncode(data):
            return urlsafe_b64encode(data).rstrip(b'=')

        def decryption_method(key_, encrypted_data):
            raw = key_.encode('utf-8')
            if len(raw) != 32:
                raise ValueError("Invalid key size.")

            nonce = b'\x00' * 16
            skey_spec = AES.new(raw, AES.MODE_GCM, nonce=nonce)
            encrypted_data = base64.urlsafe_b64decode(encrypted_data)
            ciphertext = encrypted_data[:-16]
            received_mac_tag = encrypted_data[-16:]
            decrypted = skey_spec.decrypt_and_verify(ciphertext, received_mac_tag)
            return decrypted.decode()

        request_token = urllib.parse.unquote(request_token)
        decrypted_code = decryption_method(secret_key, request_token)
        result = decrypted_code.split('|')
        manipulated_code = result[1] + '|' + result[0]
        msg = manipulated_code
        encStr = encryptAPIString(msg)
        return encStr

    def get_access_token(self, encstr) -> dict:
        params = {'apiKey': self.api_key, 'requestToken': encstr, 'state': self._state, 'versionId': self._versionid}
        response = self._postRequest("api.access.token", params)
        return response

    def get_balance(self, **kwargs):
        exchange = "NC"
        fundsResponse = self._getRequest("api.fund.details", {"exchange": exchange, "customerId": self._loginuserid})
        return FromSHAREKHAN.margin(fundsResponse, userid=self._loginuserid, client_formal_name=self.client_name)
    
    def checkStatus(self, clientID=None, **kwargs):
        """
        Check if the user is logged in to the system for SHAREKHAN API.
        return: True if the user is logged in, False otherwise.
        """
        try:
            if clientID is None:
                raise ValueError("clientID is required")
            exchange = "NC"
            params = {"exchange": exchange, "customerId": clientID}
            response = self._getRequest("api.fund.details", params)
            if response['status'] == 200 and response['data']:
                return True
            else:
                return False
        except Exception as e:
            return False

    def place_order(self, exchangeSegment, exchangeInstrumentID,
                    orderSide, productType, orderType,
                    limitPrice, stopPrice, orderQuantity, timeInForce,
                    orderUniqueIdentifier=0, clientID=None, **kwargs):
        transactionType = ToSHAREKHAN.transaction_Type(orderSide)
        orderType = ToSHAREKHAN.order_type(productType)
        productType = ToSHAREKHAN.product_type(productType)

        params = {
            "customerId": clientID,
            "scripCode": exchangeInstrumentID,
            "tradingSymbol": kwargs['symbol'],
            "exchange": exchangeSegment,
            "transactionType": transactionType,
            "quantity": orderQuantity,
            "disclosedQty": 0,
            "price": limitPrice,
            "triggerPrice": stopPrice,
            "rmsCode": "ANY",
            "afterHour": "N",
            "orderType": orderType,
            "channelUser": clientID,
            "validity": "GFD",
            "requestType": "NEW",
            "productType": productType
        }

        for k in list(params.keys()):
            if params[k] is None:
                del (params[k])

        orderResponse = self._postRequest("api.order.place", params)
        return FromSHAREKHAN.place_order(orderResponse, userid=self.userId, client_formal_name=self.client_name)

    def square_off(self, exchangeSegment, exchangeInstrumentID,
                    orderSide, productType, orderType,
                    limitPrice, stopPrice, orderQuantity, timeInForce,
                    orderUniqueIdentifier=0, clientID=None, **kwargs):
        transactionType = ToSHAREKHAN.transaction_Type(orderSide)
        orderType = ToSHAREKHAN.order_type(productType)
        productType = ToSHAREKHAN.product_type(productType)

        params = {
            "customerId": clientID,
            "scripCode": exchangeInstrumentID,
            "tradingSymbol": kwargs['symbol'],
            "exchange": exchangeSegment,
            "transactionType": transactionType,
            "quantity": orderQuantity,
            "disclosedQty": 0,
            "price": limitPrice,
            "triggerPrice": stopPrice,
            "rmsCode": "ANY",
            "afterHour": "N",
            "orderType": orderType,
            "channelUser": clientID,
            "validity": "GFD",
            "requestType": "NEW",
            "productType": productType
        }

        for k in list(params.keys()):
            if params[k] is None:
                del (params[k])

        orderResponse = self._postRequest("api.order.place", params)
        return FromSHAREKHAN.place_order(orderResponse, userid=self.userId, client_formal_name=self.client_name)
    

    def modify_order(self, orderparams, **kwargs):
        params = orderparams

        for k in list(params.keys()):
            if params[k] is None:
                del (params[k])

        orderResponse = self._postRequest("api.order.modify", params)
        return orderResponse

    def cancel_order(self, orderparams, **kwargs):
        params = orderparams

        for k in list(params.keys()):
            if params[k] is None:
                del (params[k])

        orderResponse = self._postRequest("api.order.cancel", params)
        return orderResponse

    def order_book(self, **kwargs):
        reportsResponse = self._getRequest("api.reports.day", {"customerId": self._loginuserid})
        return FromSHAREKHAN.orderbook(reportsResponse, userid=self.userId, client_formal_name=self.client_name)

    def reports(self):
        reportsResponse = self._getRequest("api.reports.day", {"customerId": self._loginuserid})
        return reportsResponse

    def get_trade(self, **kwargs):
        tradesResponse = self._getRequest("api.trades", {"customerId": self._loginuserid})
        return FromSHAREKHAN.tradebook(tradesResponse, userid=self._loginuserid, client_formal_name=self.client_name)

    def exchange(self, exchange, orderId):
        exchangeResponse = self._getRequest("api.reports.exchange",
                                            {"exchange": exchange, "customerId": self._loginuserid, "orderId": orderId})
        return exchangeResponse
    
    def get_position_netwise(self, clientID, **kwargs):
        return []

    def exchangetrades(self, exchange, orderId):
        exchangetradesResponse = self._getRequest("api.reports.exchange.trades",
                                                  {"exchange": exchange, "customerId": self._loginuserid,
                                                   "orderId": orderId})
        return exchangetradesResponse

    def get_holding(self, **kwargs):
        holdingsResponse = self._getRequest("api.holdings", {"customerId": self._loginuserid})
        return holdingsResponse

    def master(self, exchange):
        masterResponse = self._getRequest("api.master", {"exchange": exchange})
        return masterResponse

    def get_elapsed_time(self):
        return {"SHAREKHAN": self._el_time}
    
    def get_access_token_for_websocket(self):
        return {"access_token": self.access_token}

    
    def get_order_status_v2(self, orderId, clientId):
        return []
    
    def get_ltp_data(self, exchange, scripcode):
        try:
            response = self._getRequest("api.historical.data", {"exchange": exchange, "scripcode": scripcode, "daily": "daily"})
            print(response)
        except Exception as e:
            print(f'{str(e)}')

    def margin_Utilized(self, **kwargs):
        used_percentage = kwargs.get('Percentage', None)
        ltp = kwargs.get('ltp', None)
        invested_price_sum = 0
        try:
            margin = self.get_balance()
            if isinstance(margin, dict) and len(margin) > 0:
                client_data = next(iter(margin.values()))
                available_balance = client_data.get('cashAvailable', None)
        except:
            available_balance = 'NA'
        try:
            holdings = self._getRequest("api.trades", {"customerId": self._loginuserid})
            if holdings.get('status') == 200 and holdings.get('data') != 'no_records':
                invested_price_sum += sum(float(item['dp']) * float(item['holdPrice']) for item in holdings['data'])
        except Exception as e:
            print(str(e))
            invested_price_sum = 'NA'

        invested_price =round(invested_price_sum, 2) if isinstance(invested_price_sum, (int, float)) else invested_price_sum
        return {
            'broker' : self.Broker,
            'client_code': self._loginuserid,
            'client_formal_name' : self.client_name,
            'invested_price_sum': invested_price,
            'available_balance' : available_balance,
            'ltp' : ltp,
            'shares_qty' : self.calculate_quantity(available_balance, ltp),
            'shares_qty_with_invested' : self.calculate_quantity_with_invested(available_balance, invested_price, used_percentage, ltp),
        }
    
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
        
    def calculate_quantity_with_invested(self, avlb_balance, invested_price_sum ,used_percentage, stock_price):
        try:
            import math
            avlb_balance = float(avlb_balance) + float(invested_price_sum)
            used_percentage = float(used_percentage)
            stock_price = float(stock_price)
            used_amount = avlb_balance * (used_percentage / 100)
            quantity = used_amount / stock_price
            return max(math.floor(quantity), 0)
        except:
            return 'NA'