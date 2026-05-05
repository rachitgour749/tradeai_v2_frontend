import hashlib
import threading
import sys
import random
import math
import pyotp
import requests
from loguru import logger

from .transformer import ToMOSWAL, FromMOSWAL
from datetime import datetime


def _is_invalid_header_value(v):
    if v is None:
        return True
    if isinstance(v, float) and (math.isnan(v) or math.isinf(v)):
        return True
    if isinstance(v, str):
        stripped = v.strip().lower()
        if stripped in ["", "nan", "inf", "+inf", "-inf"]:
            return True
    return False


def _normalize_headers(headers):
    normalized = {}
    for k, v in headers.items():
        if _is_invalid_header_value(v):
            continue
        normalized[k] = str(v).strip()
    return normalized


def normalize_dob(dob):
    if dob is None:
        raise ValueError("DOB is required for MOSWALClient")

    dob_str = str(dob).strip()
    if not dob_str:
        raise ValueError("DOB cannot be empty")

    supported_formats = [
        "%d%m%Y",
        "%d%m%y",
        "%d-%m-%Y",
        "%d-%m-%y",
        "%d/%m/%Y",
        "%d/%m/%y",
        "%d.%m.%Y",
        "%d.%m.%y",
    ]

    for fmt in supported_formats:
        try:
            dt = datetime.strptime(dob_str, fmt)
            return dt.strftime("%d/%m/%Y")
        except ValueError:
            continue

    raise ValueError(
        f"DOB '{dob}' does not match supported formats (e.g. DDMMYYYY, DDMMYY, DD/MM/YYYY, DD-MM-YYYY)"
    )


logger.remove()
logger.add(sys.stdout, level="INFO",
           format="<green>{time: HH:mm:ss}</green> | <bold>{message}</bold>")


def log_response(message: str) -> None:
    logger.info(message)

class MOSWALClient:
    afterhours = False
    afterhours = False
    __login_link = "https://openapi.motilaloswal.com/rest/login/v7/authdirectapi"
    __get_access_token_link = "https://openapi.motilaloswal.com/rest/login/v1/getaccesstoken"
    __get_profile_link = 'https://openapi.motilaloswal.com/rest/login/v5/getprofile'
    __place_order_link = 'https://openapi.motilaloswal.com/rest/trans/v2/placeorder'
    __modify_order_link = "https://openapi.motilaloswal.com/rest/trans/v5/modifyorder"
    __cancel_order_link = "https://openapi.motilaloswal.com/rest/trans/v2/cancelorder"
    __orderbook_link = "https://openapi.motilaloswal.com/rest/book/v5/getorderbook"
    __tradebook_link = "https://openapi.motilaloswal.com/rest/book/v4/gettradebook"
    __get_order_detail_link = "https://openapi.motilaloswal.com/rest/book/v5/getorderdetailbyuniqueorderid"
    __get_trade_detail_link = "https://openapi.motilaloswal.com/rest/book/v4/gettradedetailbyuniqueorderid"
    __get_holdings_link = "https://openapi.motilaloswal.com/rest/report/v3/getdpholding"
    __get_positions_link = "https://openapi.motilaloswal.com/rest/book/v4/getposition"
    __get_margin_summary_link = "https://openapi.motilaloswal.com/rest/report/v3/getreportmarginsummary"
    __convert_positions_link = "https://openapi.motilaloswal.com/rest/trans/v2/positionconversion"
    __get_margin_detail_link = "https://openapi.motilaloswal.com/rest/report/v3/getreportmargindetail"
    __get_ltp_data_link = "https://openapi.motilaloswal.com/rest/report/v3/getltpdata"
    __get_index_data_link = "https://openapi.motilaloswal.com/rest/report/v3/getindexdatabyexchangename"
    __get_ltp_index_data_link = "https://openapi.motilaloswal.com/rest/report/v3/getindexltpdata"
    # __mac_address = "80:91:33:5d:f6:e6"  # ':'.join(['{:02x}'.format((uuid.getnode() >> ele)
    # & 0xff) for ele in range(0, 8 * 6, 8)][::-1])
    # __local_ip_address = "192.168.2.171"
    # socket.gethostbyname(socket.gethostname())
    # __public_ip_address = "157.119.91.18"
    # requests.get('https://api.ipify.org').text
    __default_tag = ""

    def __init__(self, client_code, password,
                 apikey=None, apiSecret=None, dob=None, totp=None, uat=False, email=None, **kwargs):
        if apikey is None:
            apikey = kwargs.get("apiKey")
        if apiSecret is None:
            apiSecret = kwargs.get("secretKey") or kwargs.get("apiSecret")

        # Normalize API secret
        if isinstance(apiSecret, float) and (math.isnan(apiSecret) or math.isinf(apiSecret)):
            apiSecret = None
        if isinstance(apiSecret, str) and apiSecret.strip().lower() in ["", "nan", "inf", "+inf", "-inf"]:
            apiSecret = None

        self.__session_cookie = None
        self.userid = client_code
        self.password = password
        self.apikey = apikey
        self.apisecret = str(apiSecret).strip() if apiSecret is not None else ""
        self.dob = normalize_dob(dob)
        self.totp = totp
        self.email = email
        self.client_formal_name = ""
        self.Broker = "MOSWAL"
        self.__headers = {}
        self._el_time = 0
        self.access_token = None
        self.__headers_base = {
            "Accept": "application/json",
            # MOSWAL API expects a specific UserAgent value in headers
            "User-Agent": "MOSL/V.1.1.0",
            "UserAgent": "MOSL/V.1.1.0",
            "SourceId": "WEB",
            "osname": "Windows 10",
            "osversion": "10.0.19041",
            "browsername": "Chrome",
            "browserversion": "105.0",
            "devicemodel": "AHV",
            "manufacturer": "ASUS",
            "productname": "TT",
            "productversion": "1",            
            "ClientLocalIp": "192.168.2.171",
            "ClientPublicIp": "157.119.91.18",
            "MacAddress": ":".join(f"{random.randint(0,255):02x}" for _ in range(6)),
            "ApiKey": self.apikey,
            "apisecretkey": self.apisecret,
            "vendorinfo": self.userid,
        }

        if uat is True:
            self.__login_link = self.__login_link.replace("openapi", "uatopenapi")
            self.__get_access_token_link = self.__get_access_token_link.replace("openapi", "uatopenapi")
            self.__get_profile_link = self.__get_profile_link.replace("openapi", "uatopenapi")
            self.__place_order_link = self.__place_order_link.replace("openapi", "uatopenapi")
            self.__modify_order_link = self.__modify_order_link.replace("openapi", "uatopenapi")
            self.__cancel_order_link = self.__cancel_order_link.replace("openapi", "uatopenapi")
            self.__orderbook_link = self.__orderbook_link.replace("openapi", "uatopenapi")
            self.__tradebook_link = self.__tradebook_link.replace("openapi", "uatopenapi")
            self.__get_order_detail_link = self.__get_order_detail_link.replace("openapi", "uatopenapi")
            self.__get_trade_detail_link = self.__get_trade_detail_link.replace("openapi", "uatopenapi")
            self.__get_holdings_link = self.__get_holdings_link.replace("openapi", "uatopenapi")
            self.__get_positions_link = self.__get_positions_link.replace("openapi", "uatopenapi")
            self.__get_margin_summary_link = self.__get_margin_summary_link.replace("openapi", "uatopenapi")
            self.__convert_positions_link = self.__convert_positions_link.replace("openapi", "uatopenapi")
            self.__get_margin_detail_link = self.__get_margin_detail_link.replace("openapi", "uatopenapi")
            self.__get_ltp_data_link = self.__get_ltp_data_link.replace("openapi", "uatopenapi")
            self.__get_index_data_link = self.__get_index_data_link.replace("openapi", "uatopenapi")
            self.__get_ltp_index_data_link = self.__get_ltp_index_data_link.replace("openapi", "uatopenapi")

    def __make_request(self, route: str, json: dict | None, headers: dict, proxies: dict = None, auth=None) -> dict:
        import requests
        from requests.exceptions import ProxyError, ConnectTimeout, ReadTimeout, RequestException
        try:
            headers.setdefault("Accept", "application/json")

            # Define which routes normally can use proxy
            proxy_capable_routes = [
                self.__place_order_link,
                self.__modify_order_link,
                self.__cancel_order_link,
                self.__login_link,
            ]

            # Proxy will be used only if provided
            use_proxy = bool(proxies) and route in proxy_capable_routes

            try:
                if use_proxy:
                    ip = proxies.get("http") or proxies.get("https")
                    logger.info(f"Trying with proxy: {ip}")
                    self.logmoswal(f"Trying to using proxy IP: {ip}")

                # Main request
                request_kwargs = {
                    "headers": headers,
                    "proxies": proxies if use_proxy else None,
                    "auth": auth,
                    "timeout": 15,
                }
                if json is not None:
                    request_kwargs["json"] = json

                response = requests.post(route, **request_kwargs)

            except (ProxyError, ConnectTimeout, ReadTimeout) as proxy_exception:
                logger.error(f"[REQUEST FAILED] Proxy failed: {proxy_exception}")
                self.logmoswal(f"Proxy failed. Error: {proxy_exception}")

                if route in [
                    self.__place_order_link,
                    self.__modify_order_link,
                    self.__cancel_order_link,
                ]:
                    self.logmoswal("Order API blocked due to proxy failure")
                    return {
                        "status": "FAILURE",
                        "message": "Order request aborted due to proxy connection failure."
                    }

                request_kwargs = {
                    "headers": headers,
                    "auth": auth,
                    "timeout": 25,
                }
                if json is not None:
                    request_kwargs["json"] = json

                response = requests.post(route, **request_kwargs)

            # Log which IP was actually used (safe logging)
            try:
                conn = getattr(response.raw, 'connection', None)
                sock = getattr(conn, 'sock', None)
                if sock:
                    ip_used = sock.getsockname()[0]
                    self.logmoswal(f"Request sent using IP: {ip_used}")
            except Exception as e:
                logger.debug(f"IP fetch failed: {e}")   
                self.logmoswal(f"IP fetch failed")

            self._el_time = response.elapsed.total_seconds()

            try:
                resp = response.json()
            except Exception:
                logger.warning(f"Non-JSON response received: {response.text[:200]}")
                resp = {"raw_response": response.text}

            # Handle login case (token management)
            if route == self.__login_link and resp.get('status') == 'SUCCESS':
                auth_token = resp.get('AuthToken')
                headers['Authorization'] = auth_token
                # Do not set accesstoken here, it will be set after getaccesstoken
                self.__session_cookie = response.cookies
                self.__headers = headers
                self.access_token = auth_token  # temporarily
                self.logmoswal("Login successful, getting access token...")

            if response.status_code == 200:
                return resp
            else:
                logger.error(f"[REQUEST ERROR] HTTP {response.status_code}, Body: {response.text}")
                self.logmoswal(f"HTTP Error {response.status_code}: {response.text}")
                return {
                    "status": "FAILURE",
                    "message": f"HTTP {response.status_code}",
                    "details": response.text
                }

        except RequestException as e:
            logger.exception(f"[REQUEST EXCEPTION] Exception during request to {route}: {e}")
            self.logmoswal(f"RequestException during request: {e}")
            return {"status": "FAILURE", "message": f"Something went wrong!! {e}"}
        except Exception as e:
            logger.exception(f"[UNEXPECTED ERROR] Exception: {e}")
            self.logmoswal(f"Unexpected exception during request: {e}")
            return {"status": "FAILURE", "message": f"Something went wrong!! {e}"}

    def logmoswal(self, msg):
        logger.info(f"MOSWAL: {self.userid} {msg}")

    def __gen_totp(self):
        totp_func = pyotp.TOTP(self.totp, interval=30)
        totp = totp_func.now()
        return totp

    def client_login(self, proxy_config=None, proxy_auth=None, **kwargs):
        password_hash = hashlib.sha256((self.password + self.apikey).encode('utf-8')).hexdigest()
        totp = self.__gen_totp()
        payload = {
            'Userid': self.userid,
            'Password': password_hash,
            '2FA': self.dob,
            'totp': totp
        }
        headers = self.__headers_base | {
            "apisecretkey": self.apisecret,
            "vendorinfo": self.userid,
        }
        response = self.__make_request(self.__login_link, json=payload, headers=headers,proxies=proxy_config, auth=proxy_auth)
        if response.get('status') == 'SUCCESS':
            # Now get access token
            access_resp = self.__make_request(self.__get_access_token_link, json=None, headers=self.__headers)
            if access_resp.get('status') == 'SUCCESS':
                access_token = access_resp.get('accesstoken')
                self.__headers['accesstoken'] = access_token
                self.__headers['apisecretkey'] = self.apisecret
                self.access_token = access_token
                self.logmoswal("Logged in with access token!!")
            else:
                self.logmoswal("Failed to get access token")
        self.get_profile()
        return FromMOSWAL.login(response)

    def place_order(self, exchangeSegment, exchangeInstrumentID,
                orderSide, orderType, productType, timeInForce,
                limitPrice, stopPrice, orderQuantity,
                disclosedQuantity=0, orderUniqueIdentifier=0, clientID=None,
                proxy_config=None, proxy_auth=None, **kwargs):
    
        productType = ToMOSWAL.product_type(productType, exchangeSegment)
        orderType = ToMOSWAL.order_type(orderType)
        
        exchangeSegment = "NSE" if exchangeSegment in ["NSECM", "NSEFO"] else exchangeSegment
        exchangeSegment = "BSE" if exchangeSegment in ["BSECM", "BSEFO"] else exchangeSegment
        exchangeSegment = "MCX" if exchangeSegment in ["MCXFO", "MCX"] else exchangeSegment
        
        productType = "NORMAL" if productType == "DELIVERY" and exchangeSegment in ["NSEFO", "MCX", "MCXFO"] else productType
        
        payload = {
            "exchange": exchangeSegment,
            "symboltoken": int(exchangeInstrumentID),
            "buyorsell": orderSide,
            "ordertype": orderType,
            "producttype": productType,
            "orderduration": timeInForce,
            "price": float(limitPrice),
            "triggerprice": float(stopPrice),
            "quantityinlot": int(orderQuantity),
            "disclosedquantity": int(disclosedQuantity),
            "amoorder": ['Y' if self.afterhours is True else 'N'][0],
            "tag": self.__default_tag + str(orderUniqueIdentifier) if orderUniqueIdentifier is not None else self.__default_tag,
        }

        response = self.__make_request(
            self.__place_order_link,
            json=payload,
            headers=self.__headers,
            proxies=proxy_config,
            auth=proxy_auth
        )
        print(f"[PLACE ORDER] Response: {response}")

        return FromMOSWAL.place_order(response, userid=self.userid, client_formal_name=self.client_formal_name)

    def getLotSize(self, scripcode):
        int_scripcode = int(scripcode)
        query = f"""
            SELECT LotSize FROM scripbook where Scripcode = {int_scripcode}
        """

        from sqlalchemy import create_engine, text
        from TTTFEPS.settings import BASE_DIR
        with create_engine(f'sqlite:///{BASE_DIR / "db.sqlite3"}').connect() as connection:
            result = connection.execute(text(query)).fetchone()

        return int(result[0]) if result else None
    
    def square_off(self, exchangeSegment, exchangeInstrumentID,
                    orderSide, orderType, productType, timeInForce,
                    limitPrice, stopPrice, orderQuantity,
                    disclosedQuantity=0, orderUniqueIdentifier=0, clientID=None,  proxy_config=None, proxy_auth=None, **kwargs):
        productType = ToMOSWAL.product_type(productType, exchangeSegment)
        orderType = ToMOSWAL.order_type(orderType)
        exchangeSegment = "NSE" if exchangeSegment in ["NSECM", "NSEFO"] else exchangeSegment
        exchangeSegment = "BSE" if exchangeSegment in ["BSECM", "BSEFO"] else exchangeSegment
        exchangeSegment = "MCX" if exchangeSegment in ["MCXFO", "MCX"] else exchangeSegment
        productType = "NORMAL" if productType == "DELIVERY" and exchangeSegment in ["NSEFO", "MCX",
                                                                                    "MCXFO"] else productType
       
        lot_size = self.getLotSize(exchangeInstrumentID)
        orderQuantity = int(orderQuantity/lot_size) if lot_size else int(orderQuantity)
        payload = {
            "exchange": exchangeSegment,
            "symboltoken": int(exchangeInstrumentID),
            "buyorsell": orderSide,
            "ordertype": orderType,
            "producttype": productType,
            "orderduration": timeInForce,
            "price": float(limitPrice),
            "triggerprice": float(stopPrice),
            "quantityinlot": int(orderQuantity),
            "disclosedquantity": int(disclosedQuantity),
            "amoorder": ['Y' if self.afterhours is True else 'N'][0],
            "tag": self.__default_tag + str(
                orderUniqueIdentifier) if orderUniqueIdentifier is not None else self.__default_tag,
        }
        response = self.__make_request(self.__place_order_link,
                                       json=payload, headers=self.__headers,  proxies=proxy_config,
            auth=proxy_auth)
        return FromMOSWAL.place_order(response, userid=self.userid, client_formal_name=self.client_formal_name)
    
    def modify_order(self, appOrderID,
                     modifiedOrderType,
                     modifiedOrderQuantity,
                     modifiedLimitPrice,
                     modifiedStopPrice,
                     modifiedTimeInForce,
                     last_modified_time,
                     traded_quantity,  proxy_config=None, proxy_auth=None, **kwargs):

        new_order_type = ToMOSWAL.order_type(modifiedOrderType)
        qty_traded_today = traded_quantity
        new_order_duration = 'DAY'
        payload = {
            "uniqueorderid": appOrderID,
            # "amoorder": ['Y' if self.afterhours is True else 'N'][0],
            "newordertype": new_order_type,
            "neworderduration": new_order_duration,
            "newquantityinlot": modifiedOrderQuantity,
            "newprice": modifiedLimitPrice,
            "newtriggerprice": modifiedStopPrice,
            "lastmodifiedtime": last_modified_time,
            "qtytradedtoday": qty_traded_today,
            # "clientcode": self.userid
        }
        modify_headers = self.__headers.copy()
        if modify_headers.get("vendorinfo") == self.userid:
            modify_headers.pop("vendorinfo", None)

        response = self.__make_request(self.__modify_order_link,
                                       json=payload, headers=modify_headers,  proxies=proxy_config,
            auth=proxy_auth)
        logger.info(f"Modify Order Response: {response}")
        return FromMOSWAL.modify_order(response, userid=self.userid, client_formal_name=self.client_formal_name)

    def cancel_order(self, appOrderID,  proxy_config=None, proxy_auth=None, proxy_ip=None, **kwargs):

        payload = {
            "uniqueorderid": appOrderID,
            # 'clientcode': self.userid
        }
        cancel_headers = self.__headers.copy()
        if proxy_ip:
            cancel_headers['ClientLocalIp'] = proxy_ip
        if cancel_headers.get("vendorinfo") == self.userid:
            cancel_headers.pop("vendorinfo", None)

        resp = self.__make_request(self.__cancel_order_link,
                                   json=payload, headers=cancel_headers,  proxies=proxy_config,
            auth=proxy_auth)
        logger.info(f"Cancel Order Response: {resp}")
        return FromMOSWAL.cancel_order(resp, userid=self.userid, client_formal_name=self.client_formal_name)

    def order_book(self, **kwargs):
        resp = self.__make_request(self.__orderbook_link, json=None, headers=self.__headers)
        return FromMOSWAL.orderbook(resp, userid=self.userid, client_formal_name=self.client_formal_name)

    def get_trade(self, **kwargs):
        resp = self.__make_request(self.__tradebook_link,
                                   json=None, headers=self.__headers)
        return FromMOSWAL.tradebook(resp, userid=self.userid, client_formal_name=self.client_formal_name)

    def get_nsesymboltokens(self, json_response):
        symbol_tokens_and_exchanges = []
        for entry in json_response['data']:
            nse_symboltoken = entry.get('nsesymboltoken')
            bse_symboltoken = entry.get('bsesymboltoken')

            if nse_symboltoken is not None and nse_symboltoken != 0:
                symbol_tokens_and_exchanges.append((nse_symboltoken, 'NSE'))
            elif bse_symboltoken is not None:
                symbol_tokens_and_exchanges.append((bse_symboltoken, 'BSE'))
        return symbol_tokens_and_exchanges

    def get_holding(self, **kwargs):
        client_id = kwargs.get("clientID")
        payload = None
        resp = self.__make_request(self.__get_holdings_link, json=payload, headers=self.__headers)

        if resp.get('status') != 'SUCCESS' and client_id:
            payload = {"clientcode": client_id}
            resp = self.__make_request(self.__get_holdings_link, json=payload, headers=self.__headers)

        holdings_data = FromMOSWAL.holdings(resp, userid=self.userid, client_formal_name=self.client_formal_name) \
            if 'data' in resp and resp['data'] is not None else []
        
        pos_payload = None
        pos_resp = self.__make_request(self.__get_positions_link, json=pos_payload, headers=self.__headers)
        if pos_resp.get('status') != 'SUCCESS' and client_id:
            pos_payload = {"clientcode": client_id}
            pos_resp = self.__make_request(self.__get_positions_link, json=pos_payload, headers=self.__headers)

        net_positions = FromMOSWAL.positions(pos_resp, userid=self.userid, client_formal_name=self.client_formal_name)

        net_qty_map = {}
        for pos in net_positions:
            sym = pos.get("TradingSymbol")
            qty_raw = pos.get("Quantity", 0)
            try:
                qty = int(qty_raw)
                if qty < 0: 
                    net_qty_map[sym] = qty
            except (ValueError, TypeError):
                logger.exception(f"[WARNING] Skipping invalid net position quantity for {sym}: {qty_raw}")

        # Adjust holdings based on format
        if isinstance(holdings_data, dict):
            holdings_dict = holdings_data.get("Holdings", {})
            for hld in holdings_dict.values():
                symbol = hld.get("ScripName")
                if symbol in net_qty_map:
                    qty_raw = hld.get("HoldingQuantity", 0)
                    try:
                        hld_qty = int(qty_raw)
                    except (ValueError, TypeError):
                        hld_qty = 0
                    adjusted_qty = hld_qty + net_qty_map[symbol]
                    hld["HoldingQuantity"] = adjusted_qty
                    logger.info(f"[DEBUG] Adjusted Holding for {symbol}: Original={hld_qty}, NetPos={net_qty_map[symbol]}, Final={adjusted_qty}")
        elif isinstance(holdings_data, list):
            # If it's already a list, adjust each holding directly
            for hld in holdings_data:
                symbol = hld.get("ScripName")
                if symbol in net_qty_map:
                    qty_raw = hld.get("HoldingQuantity", 0)
                    try:
                        hld_qty = int(qty_raw)
                    except (ValueError, TypeError):
                        hld_qty = 0
                    adjusted_qty = hld_qty + net_qty_map[symbol]
                    hld["HoldingQuantity"] = adjusted_qty
                    # logger.info(f"[DEBUG] Adjusted Holding for {symbol}: Original={hld_qty}, NetPos={net_qty_map[symbol]}, Final={adjusted_qty}")

        return holdings_data


    def get_positions(self, clientID=None, **kwargs):
        payload = {"clientcode": clientID} if clientID else None
        response = self.__make_request(self.__get_positions_link, json=payload, headers=self.__headers, proxies=kwargs.get('proxies'), auth=kwargs.get('auth'))
        if response.get('status') != 'SUCCESS' and clientID:
            response = self.__make_request(self.__get_positions_link, json=None, headers=self.__headers, proxies=kwargs.get('proxies'), auth=kwargs.get('auth'))
        return FromMOSWAL.positions(response, userid=self.userid, client_formal_name=self.client_formal_name)

    def convert_positions(self, exchange, scripcode, quantity, oldproduct, newproduct, **kwargs):

        if oldproduct.upper() == "INTRADAY":
         oldproduct = "VALUEPLUS"
        if newproduct.upper() == "INTRADAY":
            newproduct = "VALUEPLUS"
        payload = {
            "clientcode": self.userid,
            "exchange": exchange,
            "scripcode": scripcode,
            "quantity": quantity,
            "oldproduct": oldproduct,
            "newproduct": newproduct
        }

        # print(f"[CONVERT POSITIONS] Payload: {payload}")

        try:
            response = self.__make_request(self.__convert_positions_link, json=payload, headers=self.__headers)
            # print(f"[CONVERT POSITIONS] Response: {response}")
            return FromMOSWAL.convert_positions(response, userid=self.userid, client_formal_name=self.client_formal_name)
        except Exception as e:
            logger.error(f"[ERROR] convert_positions failed for {self.userid}: {e}", exc_info=True)
            return {
                "client": self.userid,
                "status": "failed",
                "reason": str(e)
            }

    def get_balance(self, **kwargs):
        response = self.__make_request(self.__get_margin_summary_link, headers=self.__headers, json=None, proxies=kwargs.get('proxies'), auth=kwargs.get('auth'))
        return FromMOSWAL.margin(response, userid=self.userid, client_formal_name=self.client_formal_name)
    
    def checkStatus(self, clientID=None, **kwargs):
        """
        Check if the user is logged in to the system for MOSWAL API.
        return: True if the user is logged in, False otherwise.
        """
        try:
            response = self.__make_request(self.__get_margin_summary_link, headers=self.__headers, json=None)
            if response['status'] == 'SUCCESS':
                return True
            else:
                return False
        except Exception as e:
            return False

    def get_ltp_data(self, exchange, scripcode, **kwargs):
        exchange = "NSE" if exchange in ["NSECM", "NSEFO"] else exchange
        exchange = "BSE" if exchange in ["BSECM", "BSEFO"] else exchange
        exchange = "MCX" if exchange in ["MCXFO", "MCX"] else exchange
        payload = {
            # "clientcode": self.userid,
            "exchange": exchange,
            "scripcode": scripcode
        }
        response = self.__make_request(self.__get_ltp_data_link, headers=self.__headers, json=payload)
        # if exchange.upper() in ['NSEINDEX', "BSEINDEX"]:
        #     print(f'{exchange} | {"NSE" if "NSE" in exchange.upper() else "BSE"}')
        #     payload = {
        #         "clientcode": self.userid,
        #         "exchange": "NSE",
        #         "scripcode": str(scripcode)
        #     }
        #     response = self.__make_request(self.__get_ltp_index_data_link, headers=self.__headers, json=payload)
        # else:
        #     payload = {
        #         "clientcode": self.userid,
        #         "exchange": exchange,
        #         "scripcode": scripcode
        #     }
        #     response = self.__make_request(self.__get_ltp_data_link, headers=self.__headers, json=payload)
        if response['status'] == "SUCCESS":
            return response['data']
        # return response

    def get_ltp_data_v1(self, exchange, scripcode, **kwargs):
        exchange = "NSE" if exchange in ["NSECM", "NSEFO"] else exchange
        exchange = "BSE" if exchange in ["BSECM", "BSEFO"] else exchange
        exchange = "MCX" if exchange in ["MCXFO", "MCX"] else exchange
        payload = {
            # "clientcode": self.userid,
            "exchange": exchange,
            "scripcode": scripcode
        }
        # logger.info(f"[LTP DATA] Payload: {payload}")
        response = self.__make_request(self.__get_ltp_data_link, headers=self.__headers, json=payload)
        # logger.info(f"[LTP DATA] Response: {response}")
        return response

    def get_index_data(self, exchange, **kwargs):
        payload = {
            "exchangename": exchange,
        }
        response = self.__make_request(self.__get_index_data_link, headers=self.__headers, json=payload)
        if response['status'] == "SUCCESS":
            return response['data']

    def get_margin_detail(self, **kwargs):
        response = self.__make_request(self.__get_margin_detail_link, headers=self.__headers, json=None)
        return response

    def get_order_detail(self, unique_order_id, **kwargs):

        # Set the request parameters
        payload = {
            "uniqueorderid": unique_order_id,
        }
        resp = self.__make_request(self.__get_order_detail_link,
                                   json=payload, headers=self.__headers)
        return resp

    def get_trade_detail(self, uniqueorderid, **kwargs):
        payload = {
            "uniqueorderid": uniqueorderid
        }

        resp = self.__make_request(self.__get_trade_detail_link,
                                   json=payload, headers=self.__headers)
        return resp

    def get_profile(self):
        resp = self.__make_request(self.__get_profile_link,
                                   json=None, headers=self.__headers)
        if resp['status'] == 'SUCCESS':
            self.client_formal_name = resp['data']['name']
        return resp

    def get_position_daywise(self, clientID, **kwargs):
        return self.get_positions(clientID=clientID, **kwargs)

    def get_position_netwise(self, clientID, **kwargs):
        return self.get_positions(clientID=clientID, **kwargs)

    def get_elapsed_time(self):
        return {"MOSWAL": self._el_time}

    def get_order_status(self, orderId, clientId):
        payload = {
            "uniqueorderid": orderId
        }
        response = self.__make_request(self.__get_order_detail_link,
                                       json=payload, headers=self.__headers)
        if response['data'] is not None:
            filled_orders = [
                {
                    'AppOrderID': order['uniqueorderid'],
                    'OrderAverageTradedPrice': order['averageprice'],
                    'OrderStatus': 'Filled'
                }
                for order in response['data']
                if order['orderstatus'] == 'Traded'
            ]
            return filled_orders
        
    def get_order_status_v2(self, orderId, clientId):
        payload = {
            "uniqueorderid": orderId
        }
        response = self.__make_request(self.__get_order_detail_link,
                                       json=payload, headers=self.__headers)
        if response['data'] is not None:
            latest_order = max(response['data'], key=lambda x: x['lastmodifiedtime'])
            return [{
                'AppOrderID': latest_order['uniqueorderid'],
                'price': latest_order['averageprice'],
                'OrderStatus': latest_order['orderstatus']
            }]

        return []

    def margin_Utilized(self, **kwargs) -> dict:
        used_percentage = kwargs.get('Percentage', None)
        ltp = kwargs.get('ltp', None)
        payload = {"clientcode": self.userid}
        invested_price_sum = 0
        try:
            margin = self.get_balance()
            if isinstance(margin, dict) and len(margin) > 0:
                client_data = next(iter(margin.values()))
                available_balance = client_data.get('cashAvailable', None)
        except:
            available_balance = 'NA'
        try:
            holdings = self.__make_request(self.__get_holdings_link, json=None, headers=self.__headers)
            if holdings.get('status') == 'SUCCESS' and holdings.get('data'):
                invested_price_sum += sum(item['dpquantity'] * item['buyavgprice'] for item in holdings['data'])

            net_margin = self.__make_request(self.__get_positions_link, json=None, headers=self.__headers)
            if net_margin.get('status') == 'SUCCESS' and net_margin.get('data'):
                invested_price_sum += sum(item['buyamount'] for item in net_margin['data'])

        except Exception as e:
            logger.exception(str(e))
            invested_price_sum = 'NA'

        invested_price =round(invested_price_sum, 2) if isinstance(invested_price_sum, (int, float)) else invested_price_sum
        return {
            'client_code': self.userid,
            'client_formal_name' : self.client_formal_name,
            'invested_price_sum': invested_price,
            'available_balance' : float(available_balance),
            'ltp' : kwargs.get('ltp', None),
            'shares_qty_with_invested' : self.calculate_quantity_with_invested(available_balance, invested_price, used_percentage, ltp),
            'shares_qty': self.calculate_quantity(available_balance, ltp),
            'broker' : self.Broker,
        }
    
    def calculate_quantity_with_invested(self, avlb_balance, invested_price_sum ,used_percentage, stock_price):
        try:
            import math
            avlb_balance = float(avlb_balance) + float(invested_price_sum)
            used_percentage = float(used_percentage)
            stock_price = float(stock_price)
            used_amount = avlb_balance * (used_percentage / 100)
            quantity = used_amount / stock_price
            rounded_quantity = math.floor(quantity)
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
        
    def get_access_token_for_websocket(self):
        return {"access_token": self.access_token,
                "feed_token":None,
                "api_key":self.apikey,
                "client_code": self.userid}

    def get_quantity_of_stock(self, scripcode, exchange, **kwargs):
        client_id = kwargs.get("clientID")
        payload = {"clientcode": client_id} if client_id else None
        quantity = 0
        holdings = self.__make_request(self.__get_holdings_link, json=payload, headers=self.__headers)
        if holdings.get('status') == 'SUCCESS' and holdings.get('data'):
            for holding in holdings['data']:
                if exchange == 'NSE' and holding.get('nsesymboltoken') == scripcode:
                    dp_quantity = holding.get('dpquantity', 0)
                    quantity += dp_quantity
                
        net_margin = self.__make_request(self.__get_positions_link, json=payload, headers=self.__headers)
        if net_margin.get('status') == 'SUCCESS' and net_margin.get('data'):
            for position in net_margin['data']:
                if position.get('symboltoken') == scripcode:
                    buy_quantity = position.get('buyquantity', 0)
                    sell_quantity = position.get('sellquantity', 0)
                    quantity += buy_quantity-sell_quantity
    
        return {
            'quantity' : quantity,
            'client_code': self.userid,
            'client_formal_name' : self.client_formal_name,
            'broker' : self.Broker,
        }
            
