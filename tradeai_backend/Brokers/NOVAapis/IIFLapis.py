import base64
import datetime

import requests
from Cryptodome.Cipher import AES
from pbkdf2 import PBKDF2

from .logging import log_response
from .order import Order

TODAY_TIMESTAMP = int(datetime.datetime.today().timestamp())
NEXT_DAY_TIMESTAMP = int(
    (datetime.datetime.today() + datetime.timedelta(days=1)).timestamp())


class EncryptionClient:

    def __init__(self, ENCRYPTION_KEY):
        self.iv = bytes([83, 71, 26, 58, 54, 35, 22, 11,
                         83, 71, 26, 58, 54, 35, 22, 11])
        self.enc_key = ENCRYPTION_KEY

    def encrypt(self, text):
        padded_text = bytes(text + chr(16 - len(text) % 16) * (16 - len(text) % 16), encoding="utf-8")
        key_gen = PBKDF2(self.enc_key, self.iv)

        aesiv = key_gen.read(16)
        aeskey = key_gen.read(32)
        cipher = AES.new(aeskey, AES.MODE_CBC, aesiv)

        return str(base64.b64encode(cipher.encrypt(padded_text)), encoding="utf-8")


# noinspection PyUnusedLocal
class IIFLNovaClient:
    CUSTOMER_LOGIN_ROUTE = "https://dataservice.iifl.in/openapi/prod/LoginRequest"
    PARTNER_LOGIN_ROUTE = "https://dataservice.iifl.in/openapi/prod/LoginRequestMobileForVendor"
    JWT_VALIDATION_ROUTE = "https://dataservice.iifl.in/openapi/prod/JWTOpenApiValidation"
    CLIENT_PROFILE_ROUTE = "https://dataservice.iifl.in/openapi/prod/BackoffClientProfile"

    MARGIN_ROUTE = "https://dataservice.iifl.in/openapi/prod/Margin"
    ORDER_BOOK_ROUTE = "https://dataservice.iifl.in/openapi/prod/OrderBookV2"
    TRADE_BOOK_ROUTE = "https://dataservice.iifl.in/openapi/prod/TradeBook"
    HOLDINGS_ROUTE = "https://dataservice.iifl.in/openapi/prod/Holding"
    DP_HOLDING_ROUTE = "https://dataservice.iifl.in/openapi/prod/BackoffDPHolding"
    NET_POSITIONS_ROUTE = "https://dataservice.iifl.in/openapi/prod/NetPosition"
    NET_POSITION_NET_WISE_ROUTE = "https://dataservice.iifl.in/openapi/prod/NetPositionNetWise"

    ORDER_PLACEMENT_ROUTE = "https://dataservice.iifl.in/openapi/prod/OrderRequest"
    ORDER_STATUS_ROUTE = "https://dataservice.iifl.in/openapi/prod/OrderStatus"
    TRADE_INFO_ROUTE = "https://dataservice.iifl.in/openapi/prod/TradeInformation"

    MARKET_FEED_ROUTE = "https://dataservice.iifl.in/openapi/prod/MarketFeed"
    HISTORICAL_CANDLE_ROUTE = "https://dataservice.iifl.in/openapi/prod/historical/"

    EQUITY_TRANSC_ROUTE = "https://dataservice.iifl.in/openapi/prod/BackoffEquitytransaction"
    FUTURE_TRANSC_ROUTE = "https://dataservice.iifl.in/openapi/prod/BackoffFutureTransaction"
    OPTION_TRANSC_ROUTE = "https://dataservice.iifl.in/openapi/prod/BackoffoptionTransaction"
    MF_TRANSC_ROUTE = "https://dataservice.iifl.in/openapi/prod/BackoffMutualFundTransaction"
    DP_TRANS_ROUTE = "https://dataservice.iifl.in/openapi/prod/BackoffDPTransaction"
    LEDGER_ROUTE = "https://dataservice.iifl.in/openapi/prod/BackoffLedger"

    CLIENT_PROFILE_REQUEST_CODE = "IIFLMarRQBackoffClientProfile"
    MARGIN_REQUEST_CODE = "IIFLMarRQMarginV3"
    ORDER_BOOK_REQUEST_CODE = "IIFLMarRQOrdBkV2"
    TRADE_BOOK_REQUEST_CODE = "IIFLMarRQTrdBkV1"
    HOLDINGS_REQUEST_CODE = "IIFLMarRQHoldingV2"
    DP_HOLDING_REQUEST_CODE = "IIFLMarRQBackoffDPHolding"
    NET_POSITIONS_REQUEST_CODE = "IIFLMarRQNetPositionV4"
    NET_POSITION_NETWISE_REQUEST_CODE = "IIFLMarRQNPNWV2"
    EQUITY_TRANSC_REQUEST_CODE = "IIFLMarRQBackoffEquitytransaction"
    FUTURE_TRANSC_REQUEST_CODE = "IIFLMarRQBackoffFutureTransaction"
    OPTION_TRANSC_REQUEST_CODE = "IIFLMarRQBackoffoptionTransaction"
    MF_TRANSC_REQUEST_CODE = "IIFLMarRQBackoffMutulFundTransaction"
    DP_TRANS_REQUEST_CODE = "IIFLMarRQBackoffDPTransaction"
    LEDGER_REQUEST_CODE = "IIFLMarRQBackoffLedger"

    def __init__(self, client_code,
                 app_source,
                 app_name,
                 user_key,
                 user_id,
                 api_password,
                 password,
                 email,
                 dob,
                 enc_key, **kwargs):

        self._el_time = 0
        self.Broker = "IIFLNOVA"
        (self.GENERIC_PAYLOAD, self.JWT_PAYLOAD, self.CUSTOMER_LOGIN_PAYLOAD,
         self.PARTNER_LOGIN_PAYLOAD, self.ORDER_PAYLOAD, self.HISTORICAL_CANDLE_HEADERS,
         self.HEADERS) = self._constants(app_name, user_id, api_password,
                                         user_key, app_source,
                                         enc_key)
        self.ENCRYPTION_KEY = enc_key
        self.client_code = client_code
        self.passwd = password
        self.dob = dob
        self.jwt = None
        self.email_id = email
        self.payload = self.GENERIC_PAYLOAD
        self.order_payload = self.ORDER_PAYLOAD
        self.client_login_payload = self.CUSTOMER_LOGIN_PAYLOAD
        self.partner_login_payload = self.PARTNER_LOGIN_PAYLOAD
        self.session = requests.Session()

    def client_login(self):
        encryption_client = EncryptionClient(self.ENCRYPTION_KEY)
        secret_client_code = encryption_client.encrypt(self.client_code)
        secret_passwd = encryption_client.encrypt(self.passwd)
        secret_dob = encryption_client.encrypt(self.dob)
        self.client_login_payload["body"]["ClientCode"] = secret_client_code
        self.client_login_payload["body"]["Password"] = secret_passwd
        self.client_login_payload["body"]["My2PIN"] = secret_dob
        self.client_login_payload["head"]["requestCode"] = "IIFLMarRQLoginRequestV4"
        res = self._login_request_client(self.CUSTOMER_LOGIN_ROUTE)

        try:
            message = res["body"]["Msg"]
            self.jwt = res["body"]["Token"]
        except TypeError or KeyError:
            message = "Login Failed due to IIFL's internal error."
        if message == "":
            log_response(f"IIFL: {self.client_code} Logged in!!")
            returning_var = 'success'
        else:
            log_response(f"{self.client_code} " + message)
            returning_var = 'failure'
        return returning_var

    def get_profile(self, **kwargs):
        return self._user_info_request("PROFILE")

    def get_holding(self, **kwargs):
        return self._user_info_request("HOLDINGS")

    def dp_holdings(self, **kwargs):
        return self._user_info_request("DP_HOLDINGS")

    def get_balance(self, **kwargs):
        return self._user_info_request("MARGIN")

    def order_book(self, **kwargs):
        return self._user_info_request("ORDER_BOOK")

    def get_trade(self, **kwargs):
        return self._user_info_request("TRADE_BOOK")

    def get_position_daywise(self, **kwargs):
        return self._user_info_request("NET_POSITIONS")

    def get_position_netwise(self, **kwargs):
        return self._user_info_request("NET_POSITION_NETWISE")

    def _login_request_client(self, route):
        res = self.session.post(route, json=self.client_login_payload, headers=self.HEADERS)
        try:
            return res.json()
        except requests.exceptions.JSONDecodeError:
            return res.json()

    def _user_info_request(self, data_type, **kwargs):
        payload = self.GENERIC_PAYLOAD
        payload["body"]["ClientCode"] = self.client_code
        return_type = ""
        if data_type == "MARGIN":
            request_code = self.MARGIN_REQUEST_CODE
            url = self.MARGIN_ROUTE
            return_type = "EquityMargin"
        elif data_type == "PROFILE":
            request_code = self.CLIENT_PROFILE_REQUEST_CODE
            url = self.CLIENT_PROFILE_ROUTE
        elif data_type == "ORDER_BOOK":
            request_code = self.ORDER_BOOK_REQUEST_CODE
            url = self.ORDER_BOOK_ROUTE
            return_type = "OrderBookDetail"
        elif data_type == "TRADE_BOOK":
            request_code = self.TRADE_BOOK_REQUEST_CODE
            url = self.TRADE_BOOK_ROUTE
            return_type = "TradeBookDetail"
        elif data_type == "HOLDINGS":
            request_code = self.HOLDINGS_REQUEST_CODE
            url = self.HOLDINGS_ROUTE
            return_type = "Data"
        elif data_type == "DP_HOLDINGS":
            request_code = self.DP_HOLDING_REQUEST_CODE
            url = self.DP_HOLDING_ROUTE
            return_type = "DPHolding"
        elif data_type == "NET_POSITIONS":
            request_code = self.NET_POSITIONS_REQUEST_CODE
            url = self.NET_POSITIONS_ROUTE
            return_type = "NetPositionDetail"
        elif data_type == "NET_POSITION_NETWISE":
            request_code = self.NET_POSITION_NETWISE_REQUEST_CODE
            url = self.NET_POSITION_NET_WISE_ROUTE
            return_type = "NetPositionDetail"
        else:
            raise Exception("Invalid data type requested")
        payload["head"]["requestCode"] = request_code
        response = self.session.post(url, json=payload, headers=self.HEADERS)
        self._el_time = response.elapsed.total_seconds()
        response = response.json()
        if data_type == "PROFILE":
            return response
        else:
            try:
                data = response["body"][return_type]
                return data
            except KeyError:
                return None

    def order_request(self, req_type) -> None:

        self.payload["body"]["ClientCode"] = self.client_code

        if req_type == "OP":
            url = self.ORDER_PLACEMENT_ROUTE
            self.order_payload["_ReqData"]["body"]["ClientCode"] = self.client_code
            self.order_payload["_ReqData"]["body"]["OrderRequesterCode"] = self.client_code
            res = self.session.post(url, json=self.order_payload,
                                    headers=self.HEADERS)
        elif req_type == "OS":
            url = self.ORDER_STATUS_ROUTE
            self.payload["head"]["requestCode"] = "IIFLMarRQOrdStatus"
            res = self.session.post(url, json=self.payload,
                                    headers=self.HEADERS)
        elif req_type == "TI":
            url = self.TRADE_INFO_ROUTE
            self.payload["head"]["requestCode"] = "IIFLMarRQTrdInfo"
            res = self.session.post(url, json=self.payload,
                                    headers=self.HEADERS)
        elif req_type == "MF":
            url = self.MARKET_FEED_ROUTE
            self.payload["head"]["requestCode"] = "IIFLMarRQMarketFeed"
            res = self.session.post(url, json=self.payload,
                                    headers=self.HEADERS)
            self._el_time = res.elapsed.total_seconds()
            res = res.json()
            return res["body"]
        else:
            raise Exception("Invalid request type!")

    def get_elapsed_time(self):
        return {"IIFLNOVA": self._el_time}

    def jwt_validation(self, **kwargs):
        jwt_Payload = self.JWT_PAYLOAD
        jwt_Payload["ClientCode"] = self.client_code
        jwt_Payload["JwtCode"] = self.jwt
        url = self.JWT_VALIDATION_ROUTE
        response = self.session.post(url, json=jwt_Payload, headers=self.HEADERS)
        self._el_time = response.elapsed.total_seconds()
        response = response.json()
        return response["body"]["Message"]

    def set_payload(self, order: Order) -> None:
        self.order_payload["_ReqData"]["body"]["OrderFor"] = order.order_for
        self.order_payload["_ReqData"]["body"]["Exchange"] = order.exchange
        self.order_payload["_ReqData"]["body"]["ExchangeType"] = order.exchange_segment
        self.order_payload["_ReqData"]["body"]["Price"] = order.price
        self.order_payload["_ReqData"]["body"]["OrderID"] = order.order_id
        self.order_payload["_ReqData"]["body"]["OrderType"] = order.order_type
        self.order_payload["_ReqData"]["body"]["Qty"] = order.quantity
        # Passing today's unix timestamp
        self.order_payload["_ReqData"]["body"]["OrderDateTime"] = f"/Date({TODAY_TIMESTAMP})/"
        self.order_payload["_ReqData"]["body"]["ScripCode"] = order.scrip_code
        self.order_payload["_ReqData"]["body"]["AtMarket"] = order.atmarket
        self.order_payload["_ReqData"]["body"]["RemoteOrderID"] = order.remote_order_id
        self.order_payload["_ReqData"]["body"]["ExchOrderID"] = order.exch_order_id
        self.order_payload["_ReqData"]["body"]["DisQty"] = order.DisQty
        self.order_payload["_ReqData"]["body"]["IsStopLossOrder"] = order.is_stoploss_order
        self.order_payload["_ReqData"]["body"]["StopLossPrice"] = order.stoploss_price
        self.order_payload["_ReqData"]["body"]["IsVTD"] = order.is_vtd
        self.order_payload["_ReqData"]["body"]["IOCOrder"] = order.ioc_order
        self.order_payload["_ReqData"]["body"]["IsIntraday"] = order.is_intraday
        self.order_payload["_ReqData"]["body"]["PublicIP"] = order.public_ip
        self.order_payload["_ReqData"]["body"]["AHPlaced"] = order.ahplaced
        # Passing the next day's UNIX timestamp
        self.order_payload["_ReqData"]["body"]["ValidTillDate"] = order.vtd
        self.order_payload["_ReqData"]["body"]["TradedQty"] = order.traded_qty
        self.order_payload["_ReqData"]["body"]["iOrderValidity"] = order.order_validity

    def place_order(self, order: Order, **kwargs):
        """
        Places clients fresh order
        """
        self.set_payload(order)
        self.order_payload["_ReqData"]["body"]["OrderFor"] = "P"
        return self.order_request("OP")

    def modify_order(self, order: Order, **kwargs):
        """
        Modifies an existing order
        """
        self.set_payload(order)
        self.order_payload["_ReqData"]["body"]["OrderFor"] = "M"
        return self.order_request("OP")

    def cancel_order(self, order: Order, appOrderID=None, **kwargs):
        """
        Cancels an existing order
        """
        self.set_payload(order)
        self.order_payload["_ReqData"]["body"]["OrderFor"] = "C"
        return self.order_request("OP")

    @staticmethod
    def _constants(APP_NAME, USER_ID, PASSWORD, USER_KEY,
                   APP_SOURCE, ENCRYPTION_KEY):
        HEADERS = {
            'Content-Type': 'application/json',
            'Ocp-Apim-Subscription-Key': "fc714d8e5b82438a93a95baa493ff45b"
        }

        HISTORICAL_CANDLE_HEADERS = {
            'Content-Type': 'application/json',
            'Ocp-Apim-Subscription-Key': "fc714d8e5b82438a93a95baa493ff45b",
            'x-clientcode': '',
            'x-auth-token': ''
        }

        JWT_PAYLOAD = {
            "ClientCode": "",
            "JwtCode": ""
        }

        GENERIC_PAYLOAD = {
            "head": {
                "appName": APP_NAME,
                "appVer": "1.0",
                "key": USER_KEY,
                "osName": "Android",
                "requestCode": "",
                "userId": USER_ID,
                "password": PASSWORD
            },
            "body": {
                "ClientCode": ""
            }
        }

        ORDER_PAYLOAD = {
            "_ReqData": {
                "head": {
                    "appName": APP_NAME,
                    "appVer": "1.0",
                    "key": USER_KEY,
                    "osName": "Android",
                    "requestCode": "IIFLMarRQOrdReq",
                    "userId": USER_ID,
                    "password": PASSWORD
                },
                "body": {
                    "ClientCode": ""
                }
            },
            "AppSource": int(APP_SOURCE)
        }

        CUSTOMER_LOGIN_PAYLOAD = {"head": {
            "appName": APP_NAME,
            "appVer": "1.0",
            "key": USER_KEY,
            "osName": "Android",
            "requestCode": "IIFLMarRQLoginRequestV2",
            "userId": USER_ID,
            "password": PASSWORD
        },
            "body":
                {
                    "ClientCode": "",
                    "Password": "",
                    "LocalIP": "192.168.10.10",
                    "PublicIP": "192.168.10.10",
                    "HDSerailNumber": " ",
                    "MACAddress": " ",
                    "MachineID": " ",
                    "VersionNo": "1.0.16.0",
                    "RequestNo": "1",
                    "My2PIN": "",
                    "ConnectionType": "1"
                }
        }

        encryption_client_payload = EncryptionClient(ENCRYPTION_KEY)

        PARTNER_LOGIN_PAYLOAD = {"head": {
            "appName": APP_NAME,
            "appVer": "1.0",
            "key": USER_KEY,
            "osName": "Android",
            "requestCode": "IIFLMarRQLoginForVendor",
            "userId": encryption_client_payload.encrypt(USER_ID),
            "password": encryption_client_payload.encrypt(PASSWORD)
        },
            "body":
                {
                    "Email_id": "",
                    "ContactNumber": "",
                    "LocalIP": "192.168.10.10",
                    "PublicIP": "192.168.10.10",
                }
        }
        return (GENERIC_PAYLOAD, JWT_PAYLOAD, CUSTOMER_LOGIN_PAYLOAD,
                PARTNER_LOGIN_PAYLOAD, ORDER_PAYLOAD, HISTORICAL_CANDLE_HEADERS, HEADERS)

    def get_order_status_v2(self, orderId, clientId):
        return []