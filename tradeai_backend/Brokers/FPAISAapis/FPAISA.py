import base64
import datetime

import pyotp

try:
    from transformer import FromFPAISA, ToFPAISA
    from Brokers.CliDeps import log_response

except ImportError:
    from .transformer import FromFPAISA, ToFPAISA
    from Brokers.CliDeps import log_response

import requests
from Cryptodome.Cipher import AES
from pbkdf2 import PBKDF2

TODAY_TIMESTAMP = int(datetime.datetime.today().timestamp())
NEXT_DAY_TIMESTAMP = int(
    (datetime.datetime.today() + datetime.timedelta(days=1)).timestamp())


# noinspection PyShadowingNames,PyTypedDict
class FPAISAClient:
    __base_url = 'https://Openapi.5paisa.com/VendorsAPI/Service1.svc/'
    iv = bytes([83, 71, 26, 58, 54, 35, 22, 11,
                83, 71, 26, 58, 54, 35, 22, 11])

    def __init__(self, client_code,
                 app_source,
                 app_name,
                 user_key,
                 user_id,
                 api_password,
                 enc_key,
                 pin,
                 totp,
                 **kwargs):
        self.client_code = client_code
        self.app_source = app_source
        self.api_password = api_password
        self.app_name = app_name
        self.user_key = user_key
        self.user_id = user_id
        self.totp = totp
        self.pin = pin
        self.enc_key = enc_key
        self.Broker = "FPAISA"

        self._el_time = 0
        self.client_formal_name = None
        self.session_cookie = None
        self.jwt_token = None
        self.afterhours = False
        self.__headers = {'Content-Type': 'application/json'}
        self._at = None
        self.__payload = {
            'head':
                {
                    'key': self.user_key,
                    'Key': self.user_key
                },
            "body": {
                "ClientCode": self.client_code,
            }
        }

    def client_login(self):
        totp = pyotp.TOTP(self.totp).now()
        payload = self.__payload.copy()
        payload['head'] = {
            "Key": self.user_key
        }
        payload['body'] = {
            "Email_ID": self.client_code,
            "TOTP": totp,
            "PIN": self.pin
        }
        result=self.__make_request('TOTPLogin', payload, "Login")
        if self.req_token is None:
            return "Failed to login"
        n_payload = self.__payload.copy()
        n_payload['body'] = {
            "Email_ID": self.client_code,
            "TOTP": totp,
            "PIN": self.pin,
            "RequestToken": self.req_token,
            "EncryKey": self.enc_key,
            "UserId": self.user_id
        }
        response = self.__make_request('GetAccessToken', n_payload, "Login")
        try:
            self.client_formal_name = response['body']['ClientName']
        except:
            pass
        return FromFPAISA.login(response, client_formal_name=self.client_formal_name)
    def __make_request(self, route, payload, function):
        response = requests.post(self.__base_url + route, json=payload, headers=self.__headers,
                                 cookies=self.session_cookie)
        resp = response.json()
        if response.status_code == 200 and resp['body'] is not None:
            self._el_time = response.elapsed.total_seconds()
            if function == 'Login':
                self.session_cookie = response.cookies
                if resp['body'].get('RequestToken', None):
                    self.req_token = resp['body']['RequestToken']
                elif resp['body'].get('AccessToken', None):
                    self.jwt_token = resp['body']['AccessToken']
                    self.__headers["Authorization"] = f'Bearer {self.jwt_token}'
                    self.__profile = resp['body']
                    self.logfpaisa(f"Logged in!!")
            return resp
        else:
            return None

    def place_order(self, exchangeSegment, exchangeInstrumentID,
                    orderSide, productType,
                    limitPrice, stopPrice, orderQuantity, timeInForce,
                    orderUniqueIdentifier=0, **kwargs):

        from client.views import ScripBook
        exchange_type = ScripBook.getExcTypeByScripCode(scrip_code=int(exchangeInstrumentID))
        exchange = ToFPAISA.exchange(exchangeSegment)
        productType = ToFPAISA.product_type(productType)
        orderQuantity = int(orderQuantity)
        limitPrice = float(limitPrice)
        stopPrice = float(stopPrice)
        orderUniqueIdentifier = str(orderUniqueIdentifier)
        payload = self.__payload
        payload["body"] = {
            'ClientCode': self.client_code,
            "Exchange": exchange,
            "ExchangeType": exchange_type,
            "Qty": orderQuantity,
            "Price": limitPrice,
            "OrderType": orderSide,
            "ScripCode": exchangeInstrumentID,
            "IsIntraday": productType,
            "StopLossPrice": stopPrice,
            "IsAHOrder": ['Y' if self.afterhours else "N"][0],
            "RemoteOrderID": orderUniqueIdentifier,
        }
        response = self.__make_request('V1/PlaceOrderRequest', payload, "PlaceOrder")
        return FromFPAISA.place_order(response, userid=self.user_id, client_formal_name=self.client_formal_name)
    
    def square_off(self, exchangeSegment, exchangeInstrumentID,
                    orderSide, productType,
                    limitPrice, stopPrice, orderQuantity, timeInForce,
                    orderUniqueIdentifier=0, **kwargs):

        from client.views import ScripBook
        exchange_type = ScripBook.getExcTypeByScripCode(scrip_code=int(exchangeInstrumentID))
        exchange = ToFPAISA.exchange(exchangeSegment)
        productType = ToFPAISA.product_type(productType)
        orderQuantity = int(orderQuantity)
        limitPrice = float(limitPrice)
        stopPrice = float(stopPrice)
        orderUniqueIdentifier = str(orderUniqueIdentifier)
        payload = self.__payload
        payload["body"] = {
            'ClientCode': self.client_code,
            "Exchange": exchange,
            "ExchangeType": exchange_type,
            "Qty": orderQuantity,
            "Price": limitPrice,
            "OrderType": orderSide,
            "ScripCode": exchangeInstrumentID,
            "IsIntraday": productType,
            "StopLossPrice": stopPrice,
            "IsAHOrder": ['Y' if self.afterhours else "N"][0],
            "RemoteOrderID": orderUniqueIdentifier,
        }
        response = self.__make_request('V1/PlaceOrderRequest', payload, "PlaceOrder")
        return FromFPAISA.place_order(response, userid=self.user_id, client_formal_name=self.client_formal_name)

    def modify_order(self, appOrderID=None,
                     modifiedLimitPrice=None,
                     modifiedStopPrice=None,
                     modifiedOrderQuantity=None, **kwargs):
        payload = self.__payload
        modifiedOrderQuantity = int(modifiedOrderQuantity)
        modifiedLimitPrice = float(modifiedLimitPrice)
        modifiedStopPrice = float(modifiedStopPrice)
        payload["body"] = {
            "ExchOrderID": f"{appOrderID}"
        }
        if modifiedOrderQuantity:
            payload["body"]["Qty"] = modifiedOrderQuantity
        if modifiedLimitPrice:
            payload["body"]["Price"] = modifiedLimitPrice
        if modifiedStopPrice:
            payload["body"]["StopLossPrice"] = modifiedStopPrice
        response = self.__make_request('V1/ModifyOrderRequest', payload, "ModifyOrder")
        return FromFPAISA.modify_order(response, userid=self.user_id, client_formal_name=self.client_formal_name)

    def cancel_order(self, appOrderID=None, **kwargs):
        appOrderID = str(appOrderID)
        payload = self.__payload
        payload["body"] = {
            "ExchOrderID": appOrderID
        }
        response = self.__make_request('V1/CancelOrderRequest', payload, "CancelOrder")
        return FromFPAISA.cancel_order(response, userid=self.user_id, client_formal_name=self.client_formal_name)

    def get_balance(self, **kwargs):
        payload = self.__payload
        payload["body"] = {
            "ClientCode": self.client_code
        }
        response = self.__make_request('V4/Margin', payload, "Margin")
        return FromFPAISA.margin(response, userid=self.client_code, client_formal_name=self.client_formal_name)

    def checkStatus(self, clientID=None, **kwargs):
        """
        Check if the user is logged in to the system for FPAISA API.
        return: True if the user is logged in, False otherwise.
        """
        try:
            if clientID is None:
                raise ValueError("clientID is required")

            payload = self.__payload
            payload["body"] = {
                "ClientCode": clientID
            }
            response = self.__make_request('V4/Margin', payload, "Margin")
            if response['head']['statusDescription'] == 'Success':
                return True
            else:
                return False
        except Exception as e:
            return False
        
    def get_position_daywise(self, **kwargs):
        payload = self.__payload
        payload["body"] = {
            "ClientCode": self.client_code
        }
        response = self.__make_request('V2/NetPositionNetWise', payload, "Postions")
        return FromFPAISA.positions(response, userid=self.user_id, client_formal_name=self.client_formal_name)

    def get_position_netwise(self, **kwargs):
        payload = self.__payload
        payload["body"] = {
            "ClientCode": self.client_code
        }
        response = self.__make_request('V2/NetPositionNetWise', payload, "Postions")
        return FromFPAISA.positions(response, userid=self.user_id, client_formal_name=self.client_formal_name)

    def get_holding(self, **kwargs):
        payload = self.__payload
        payload["body"] = {
            "ClientCode": self.client_code
        }
        response = self.__make_request('V3/Holding', payload, "Holdings")
        return FromFPAISA.holdings(response, userid=self.user_id, client_formal_name=self.client_formal_name)

    def order_book(self, **kwargs):
        payload = self.__payload
        payload["body"] = {
            "ClientCode": self.client_code
        }
        response = self.__make_request('V3/OrderBook', payload, "OrderBook")
        return FromFPAISA.orderbook(response, userid=self.user_id, client_formal_name=self.client_formal_name)

    def get_trade(self, **kwargs):
        payload = self.__payload
        payload["body"] = {
            "ClientCode": self.client_code
        }
        response = self.__make_request('V1/TradeBook', payload, "TradeBook")
        return FromFPAISA.tradebook(response, userid=self.user_id, client_formal_name=self.client_formal_name)

    def get_profile(self):
        return self.__profile

    def get_elapsed_time(self):
        return {"FPAISA": self._el_time}

    def __encrypt(self, text):
        padded_text = bytes(text + chr(16 - len(text) % 16) * (16 - len(text) % 16), encoding="utf-8")
        key_gen = PBKDF2(self.enc_key, self.iv)
        aesiv = key_gen.read(16)
        aeskey = key_gen.read(32)
        cipher = AES.new(aeskey, AES.MODE_CBC, aesiv)
        return str(base64.b64encode(cipher.encrypt(padded_text)), encoding="utf-8")

    def logfpaisa(self, msg):
        log_response(f"FPAISA: {self.client_code} {msg}")

    def get_order_status_v2(self, orderId, clientId):
        return []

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

        payload = self.__payload
        payload["body"] = {
            "ClientCode": self.client_code
        }
        try:
            holdings = self.__make_request('V1/TradeBook', payload, "TradeBook")
            if holdings['head']['statusDescription'] == 'Success' and holdings['body']['TradeBookDetail'] is not None:
                invested_price_sum += sum(float(item['Qty']) * float(item['Rate']) for item in holdings['body']['TradeBookDetail'])
        except Exception as e:
            print(str(e))
            invested_price_sum = 'NA'
        invested_price =round(invested_price_sum, 2) if isinstance(invested_price_sum, (int, float)) else invested_price_sum
        return {
            'broker' : self.Broker,
            'client_code': self.client_code,
            'client_formal_name' : self.client_formal_name,
            'invested_price_sum': invested_price,
            'available_balance' : available_balance,
            'ltp' : ltp,
            'shares_qty' : self.calculate_quantity(available_balance, ltp),
            'shares_qty_with_invested' : self.calculate_quantity_with_invested(available_balance, invested_price, used_percentage, ltp)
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
        
    def get_quantity_of_stock(self, scripcode, exchange, **kwargs):
        quantity = 0
        payload = self.__payload
        payload["body"] = {
            "ClientCode": self.client_code
        }
        try:
            holdings = self.__make_request('V1/TradeBook', payload, "TradeBook")
            if holdings['head']['statusDescription'] == 'Success' and holdings['body']['TradeBookDetail'] is not None:
                for holding in holdings['body']['TradeBookDetail']:
                    if holding['exchange'] == exchange and holding['symboltoken'] == str(scripcode):
                        quantity += int(holding['quantity'])
        except:
            pass
        
        try:
            net_margin = self._getRequest("api.position")
            if net_margin['message'] == 'SUCCESS' and net_margin['data']:
                for net in net_margin['data']:
                    if net['exchange'] == exchange and net['symboltoken'] == str(scripcode):
                        quantity += int(net['netqty'])
        except:
            pass

        return {
            'quantity' : quantity,
            'client_code': self.client_code,
            'client_formal_name' : self.client_formal_name,
            'broker' : self.Broker,
        }

