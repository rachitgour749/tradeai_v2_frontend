from six.moves.urllib.parse import urljoin
import json
import logging
import requests
from requests import get
import re, uuid
import socket
import os
# import logzero
# from logzero import logger
import time
import pyotp
from .transformer import ToAngelOneApis, FromAngelOneApis
logger = logging.getLogger(__name__)
from sqlalchemy import create_engine, text
from TTTFEPS.settings import BASE_DIR

class AngelOneClient(object):
    #_rootUrl = "https://openapisuat.angelbroking.com"
    _rootUrl="https://apiconnect.angelbroking.com" #prod endpoint
    #_login_url ="https://smartapi.angelbroking.com/login"
    _login_url="https://smartapi.angelbroking.com/publisher-login" #prod endpoint
    _default_timeout = 7  # In seconds

    _routes = {
        "api.login":"/rest/auth/angelbroking/user/v1/loginByPassword",
        "api.logout":"/rest/secure/angelbroking/user/v1/logout",
        "api.token": "/rest/auth/angelbroking/jwt/v1/generateTokens",
        "api.refresh": "/rest/auth/angelbroking/jwt/v1/generateTokens",
        "api.user.profile": "/rest/secure/angelbroking/user/v1/getProfile",

        "api.order.place": "/rest/secure/angelbroking/order/v1/placeOrder",
        "api.order.placefullresponse": "/rest/secure/angelbroking/order/v1/placeOrder",
        "api.order.modify": "/rest/secure/angelbroking/order/v1/modifyOrder",
        "api.order.cancel": "/rest/secure/angelbroking/order/v1/cancelOrder",
        "api.order.book":"/rest/secure/angelbroking/order/v1/getOrderBook",
        
        "api.ltp.data": "/rest/secure/angelbroking/order/v1/getLtpData",
        "api.trade.book": "/rest/secure/angelbroking/order/v1/getTradeBook",
        "api.rms.limit": "/rest/secure/angelbroking/user/v1/getRMS",
        "api.holding": "/rest/secure/angelbroking/portfolio/v1/getHolding",
        "api.position": "/rest/secure/angelbroking/order/v1/getPosition",
        "api.convert.position": "/rest/secure/angelbroking/order/v1/convertPosition",

        "api.gtt.create":"/gtt-service/rest/secure/angelbroking/gtt/v1/createRule",
        "api.gtt.modify":"/gtt-service/rest/secure/angelbroking/gtt/v1/modifyRule",
        "api.gtt.cancel":"/gtt-service/rest/secure/angelbroking/gtt/v1/cancelRule",
        "api.gtt.details":"/rest/secure/angelbroking/gtt/v1/ruleDetails",
        "api.gtt.list":"/rest/secure/angelbroking/gtt/v1/ruleList",

        "api.candle.data":"/rest/secure/angelbroking/historical/v1/getCandleData",
        "api.market.data":"/rest/secure/angelbroking/market/v1/quote",
        "api.search.scrip": "/rest/secure/angelbroking/order/v1/searchScrip",
        "api.allholding": "/rest/secure/angelbroking/portfolio/v1/getAllHolding",

        "api.individual.order.details": "/rest/secure/angelbroking/order/v1/details/",
        "api.margin.api" : 'rest/secure/angelbroking/margin/v1/batch'
    }

    try:
        clientPublicIp= " " + get('https://api.ipify.org').text
        if " " in clientPublicIp:
            clientPublicIp=clientPublicIp.replace(" ","")
        hostname = socket.gethostname()
        clientLocalIp=socket.gethostbyname(hostname)
    except Exception as e:
        logger.error(f"Exception while retriving IP Address,using local host IP address: {e}")
    finally:
        clientPublicIp="106.193.147.98"
        clientLocalIp="127.0.0.1"
    clientMacAddress=':'.join(re.findall('..', '%012x' % uuid.getnode()))
    accept = "application/json"
    userType = "USER"
    sourceID = "WEB"

    def __init__(self,
                apiKey=None,
                access_token=None,
                refresh_token=None,
                feed_token=None,
                client_code=None,
                root=None,
                debug=False,
                timeout=None,
                proxies=None, 
                pool=None, 
                disable_ssl=False,
                accept=None,
                userType=None,
                sourceID=None,
                Authorization=None,
                clientPublicIP=None,
                clientMacAddress=None,
                clientLocalIP=None,
                secretKey=None,
                password = None,
                totp = None,
                client_formal_name = None,
                Broker = 'ANGELONE',
                email =None,
                **kwargs):
        self.debug = debug
        self.api_key = apiKey
        self.session_expiry_hook = None
        self.disable_ssl = disable_ssl
        self.access_token = access_token
        self.refresh_token = refresh_token
        self.feed_token = feed_token
        self.client_code = client_code
        self.proxies = proxies if proxies else {}
        self.root = root or self._rootUrl
        self.timeout = timeout or self._default_timeout
        self.Authorization= None
        self.clientLocalIP=self.clientLocalIp
        self.clientPublicIP=self.clientPublicIp
        self.clientMacAddress=self.clientMacAddress
        self.privateKey=apiKey
        self.accept=self.accept
        self.userType=self.userType
        self.sourceID=self.sourceID
        self.password = password
        self.totp = totp
        self.Broker = Broker
        self.secretKey = apiKey
        self._el_time = 0
        self.client_formal_name = client_formal_name
        self.userid = client_code
        self.email = email

        if pool:
            self.reqsession = requests.Session()
            reqadapter = requests.adapters.HTTPAdapter(**pool)
            self.reqsession.mount("https://", reqadapter)
            logger.info(f"in pool")
        else:
            self.reqsession = requests

        # disable requests SSL warning
        requests.packages.urllib3.disable_warnings()
    def requestHeaders(self):
        return{
            "Content-type":self.accept,
            "X-ClientLocalIP": self.clientLocalIp,
            "X-ClientPublicIP": self.clientPublicIp,
            "X-MACAddress": self.clientMacAddress,
            "Accept": self.accept,
            "X-PrivateKey": self.privateKey,
            "X-UserType": self.userType,
            "X-SourceID": self.sourceID
        }

    def setSessionExpiryHook(self, method):
        if not callable(method):
            raise TypeError("Invalid input type. Only functions are accepted.")
        self.session_expiry_hook = method
    
    def getUserId(self):
        return self.userId

    def setUserId(self,id):
        self.userId=id

    def setAccessToken(self, access_token):

        self.access_token = access_token

    def setRefreshToken(self, refresh_token):

        self.refresh_token = refresh_token

    def setFeedToken(self,feedToken):
        
        self.feed_token=feedToken

    def getfeedToken(self):
        return self.feed_token

    
    def login_url(self):
        """Get the remote login url to which a user should be redirected to initiate the login flow."""
        return "%s?api_key=%s" % (self._login_url, self.api_key)
    
    def _request(self, route, method, parameters=None, **kwargs):
        import requests
        from requests.exceptions import ProxyError, ConnectTimeout, ReadTimeout
        from urllib.parse import urlparse
        import json

        params = parameters.copy() if parameters else {}
        uri = self._routes[route].format(**params)
        url = urljoin(self.root, uri)

        headers = self.requestHeaders()
        if self.access_token:
            headers["Authorization"] = f"Bearer {self.access_token}"

        if self.debug:
            logger.debug(f"Request: {method} {url} {params} {headers}")

        # Enable proxy for ALL routes if a proxy is provided
        # This prevents the server IP from being rate-limited during bulk data fetches (holdings, etc.)
        proxy_dict = kwargs.get("proxies")
        auth = kwargs.get("auth")

        try:
            r = requests.request(
                method,
                url,
                data=json.dumps(params) if method in ["POST", "PUT"] else None,
                params=params if method in ["GET", "DELETE"] else None,
                headers=headers,
                verify=not self.disable_ssl,
                allow_redirects=True,
                timeout=self.timeout,
                proxies=proxy_dict,
                auth=auth,
            )

            # --- IP LOGGING ---
            try:
                if is_proxy_required:
                    if proxy_dict:
                        proxy_url = proxy_dict.get("http") or proxy_dict.get("https")
                        if proxy_url:
                            from urllib.parse import urlparse
                            parsed = urlparse(proxy_url)
                            print(f"Order placed using proxy IP: {parsed.hostname}")
                    else:
                        conn = getattr(r.raw, 'connection', None)
                        sock = getattr(conn, 'sock', None)
                        if sock:
                            print(f"Order placed using direct IP: {sock.getsockname()[0]}")
                        else:
                            print("Could not retrieve IP (no socket found)")
            except Exception as ip_err:
                print(f"Could not retrieve IP address: {ip_err}")

            self._el_time = r.elapsed.total_seconds()

        except Exception as e:
            print(f"Request error: {e}")
            raise e

        # --- RESPONSE HANDLING ---
        content_type = r.headers.get("Content-Type", "").lower()
        if "json" in content_type:
            try:
                data = r.json()
            except ValueError:
                return {"status": "FAILURE", "message": "Invalid JSON response"}

            if data.get("error_type"):
                if self.session_expiry_hook and r.status_code == 403 and data["error_type"] == "TokenException":
                    self.session_expiry_hook()
                exp = getattr(ex, data["error_type"], ex.GeneralException)
                raise exp(data["message"], code=r.status_code)
            return data

        elif "csv" in content_type:
            return r.content
        else:
            return {"status": "FAILURE", "message": f"Unknown Content-Type: {content_type}"}

    def _deleteRequest(self, route, params=None):
        """Alias for sending a DELETE request."""
        return self._request(route, "DELETE", params)
    def _putRequest(self, route, params=None):
        """Alias for sending a PUT request."""
        return self._request(route, "PUT", params)
    def _postRequest(self, route, params=None, **kwargs):
        """Alias for sending a POST request."""
        return self._request(route, "POST", params, **kwargs)

    def _getRequest(self, route, params=None):
        """Alias for sending a GET request."""
        return self._request(route, "GET", params)

    def client_login(self): 
        totp = pyotp.TOTP(self.totp).now()
        params={"clientcode":self.client_code,"password":self.password,"totp":totp}
        response=self._postRequest("api.login",params)
        if response['status'] == True:
            jwtToken=response['data']['jwtToken']
            self.setAccessToken(jwtToken)
            refreshToken = response['data']['refreshToken']
            feedToken = response['data']['feedToken']
            self.setRefreshToken(refreshToken)
            self.setFeedToken(feedToken)
            try:
                user = self.getProfile(refreshToken)
                id = user['data']['clientcode'] or params.get("clientcode")
                self.setUserId(id)
                user['data']['jwtToken'] = "Bearer " + jwtToken
                user['data']['refreshToken'] = refreshToken
                user['data']['feedToken'] = feedToken
                self.client_formal_name = user['data']['name']
            except:
                self.client_formal_name = ''
        return FromAngelOneApis.login(response, userid=getattr(self, 'userId', self.client_code), client_formal_name=self.client_formal_name)
            
    def terminateSession(self,clientCode):
        logoutResponseObject=self._postRequest("api.logout",{"clientcode":clientCode})
        return logoutResponseObject

    def generateToken(self,refresh_token):
        response=self._postRequest('api.token',{"refreshToken":refresh_token})
        jwtToken=response['data']['jwtToken']
        feedToken=response['data']['feedToken']
        self.setFeedToken(feedToken)
        self.setAccessToken(jwtToken)

        return response

    def renewAccessToken(self):
        response =self._postRequest('api.refresh', {
            "jwtToken": self.access_token,
            "refreshToken": self.refresh_token,
            
        })
       
        tokenSet={}

        if "jwtToken" in response:
            tokenSet['jwtToken']=response['data']['jwtToken']
        tokenSet['clientcode']=self. userId   
        tokenSet['refreshToken']=response['data']["refreshToken"]
       
        return tokenSet

    def getProfile(self,refreshToken):
        user=self._getRequest("api.user.profile",{"refreshToken":refreshToken})
        return user

    def place_order(self, exchangeSegment, exchangeInstrumentID,
                    orderSide, productType, orderType,
                    limitPrice, stopPrice, orderQuantity, timeInForce,
                    orderUniqueIdentifier=0, clientID=None, proxy_config=None, proxy_auth=None, **kwargs):
        requiredSymbolName=None
        if ('NSECM' in exchangeSegment): # or 'BSECM' in exchangeSegment
            kwargs['symbol'] += '-EQ'
            requiredSymbolName =kwargs['symbol'];
        else:
            requiredSymbolName = self.resolve_fo_name(str(kwargs['symbol']));
        
        #if not limitPrice or float(limitPrice) == 0.0:    #I have made changes for fno basket issue
            #orderType = 'MARKET'

        variety = ToAngelOneApis.get_variety(orderType)    
        orderType = ToAngelOneApis.order_type(orderType)
        product_type = ToAngelOneApis.product_type(productType, exchangeSegment)
        exchange = ToAngelOneApis.exchange(exchangeSegment)
        #variety = ToAngelOneApis.variety(int(limitPrice))
        
        params = {
            "variety": variety,
            "tradingsymbol":requiredSymbolName,
            "symboltoken":exchangeInstrumentID,
            "transactiontype":orderSide,
            "exchange":exchange,
            "ordertype":orderType,
            "producttype":product_type,
            "duration":"DAY",
            "price": float(limitPrice), #if orderType != 'MARKET' and limitPrice not in [None, '', 0, '0', '0.0'] else None,
            "squareoff":"0",
            "triggerprice":stopPrice,
            #"stoploss":stopPrice,
            "quantity":int(orderQuantity * kwargs['lotsize']),
            "ordertag":str(orderUniqueIdentifier)
        }   
       
        for k in list(params.keys()):
            if params[k] is None :
                del(params[k])
        # Check if proxy is configured
        if proxy_config:
            proxy_ip = proxy_config.get("http") or proxy_config.get("https")
            print(f"Order request is going via proxy: {proxy_ip}")
        else:
            print(" No proxy used for order request.")
        response= self._postRequest("api.order.place", params, proxies=proxy_config, auth=proxy_auth)       
        user_details = self.getProfile(self.refresh_token)
        client_formal_name = user_details['data']['name']
        return FromAngelOneApis.place_order(response, userid=self.userId, client_formal_name=client_formal_name)
    
    def square_off(self, exchangeSegment, exchangeInstrumentID,
                    orderSide, productType, orderType,
                    limitPrice, stopPrice, orderQuantity, timeInForce,
                    orderUniqueIdentifier=0, clientID=None, proxy_config=None, proxy_auth=None, **kwargs):
                    
        # if ('NSECM' in exchangeSegment or 'BSECM' in exchangeSegment):
        #     kwargs['symbol'] += '-EQ'           
         
        # Preserve original order type for determining variety, then map to AngelOne order_type
        original_order_type = orderType
        orderType = ToAngelOneApis.order_type(orderType)
        product_type = ToAngelOneApis.product_type(productType, exchangeSegment)
        exchange = ToAngelOneApis.exchange(exchangeSegment)
        # Determine variety based on orderType (MARKET/LIMIT/STOPMARKET/STOPLIMIT)
        # Use get_variety so STOP types map to STOPLOSS and others to NORMAL
        try:
            variety = ToAngelOneApis.get_variety(original_order_type)
        except Exception:
            # Fallback: infer variety from limitPrice as before
            variety = ToAngelOneApis.variety(int(limitPrice))
        # Normalize tradingsymbol similar to place_order: append '-EQ' for cash segments or resolve F&O name
        requiredSymbolName = None
        if ('NSECM' in exchangeSegment or 'BSECM' in exchangeSegment):
            # ensure symbol ends with -EQ for cash segments
            kwargs['symbol'] = kwargs.get('symbol', '') + '-EQ' if not str(kwargs.get('symbol', '')).endswith('-EQ') else kwargs.get('symbol', '')
            requiredSymbolName = kwargs['symbol']
        else:
            requiredSymbolName = self.resolve_fo_name(str(kwargs.get('symbol', '')))

        params = {
            "variety":variety,
            "tradingsymbol":requiredSymbolName,
            "symboltoken":exchangeInstrumentID,
            "transactiontype":orderSide,
            "exchange":exchange,
            "ordertype":orderType,
            "producttype":product_type,
            "duration":"DAY",
            "price":limitPrice,
            "squareoff":"0",
            "stoploss":stopPrice,
            "quantity":int(orderQuantity),
            "ordertag":str(orderUniqueIdentifier)
        }
        
        for k in list(params.keys()):
            if params[k] is None :
                del(params[k])
        response= self._postRequest("api.order.place", params,proxies=proxy_config, auth=proxy_auth)
        user_details = self.getProfile(self.refresh_token)
        client_formal_name = user_details['data']['name']
        return FromAngelOneApis.place_order(response, userid=self.userId, client_formal_name=client_formal_name)

    def placeOrderFullResponse(self,orderparams):
        params=orderparams
        for k in list(params.keys()):
            if params[k] is None :
                del(params[k])
        response= self._postRequest("api.order.placefullresponse", params)
        if response is not None and response.get('status', False):
            if 'data' in response and response['data'] is not None and 'orderid' in response['data']:
                orderResponse = response
                return orderResponse
            else:
                logger.error(f"Invalid response format: {response}")
        else:
            logger.error(f"API request failed: {response}")
        return None
    
    def modify_order(self, appOrderID,
                     modifiedOrderType,
                     modifiedOrderQuantity,
                     modifiedLimitPrice,
                     modifiedStopPrice,
                     modifiedTimeInForce,proxy_config=None, proxy_auth=None,
                     **kwargs):
        try:           
            order_unique_identifier = kwargs.get('orderUniqueIdentifier', None)
            modified_product_type = kwargs.get('modifiedProductType', None)
            #order_details =self.individual_order_details(order_unique_identifier)
            variety= kwargs.get('variety', None)
            lotsize= kwargs.get('lotsize', 1)
            tradingsymbol = kwargs.get('traded_symbol', None)
            symboltoken = kwargs.get('exchange_instrument_id', 0)
            exchange = kwargs.get('traded_exchange', None)
            params = {
                "variety":variety, 
                "orderid":appOrderID,
                "ordertype":ToAngelOneApis.order_type(modifiedOrderType),
                "producttype":modified_product_type,
                "duration":modifiedTimeInForce,
                "price":modifiedLimitPrice,
                "triggerprice":modifiedStopPrice,
                "quantity":modifiedOrderQuantity * lotsize,
                "tradingsymbol":tradingsymbol,
                "symboltoken":symboltoken,                
                "exchange":exchange,
                "ordertag":str(order_unique_identifier)
            }
            
            for k in list(params.keys()):
                if params[k] is None:
                    del(params[k])

            response= self._postRequest("api.order.modify", params,proxies=proxy_config, auth=proxy_auth)
            return FromAngelOneApis.modify_order(response, userid=self.userId, client_formal_name=self.client_formal_name)
        except Exception as e:
            print(f"Unexpected error: {e}")
    def cancel_order(self, appOrderID=None, proxy_config=None, proxy_auth=None, **kwargs):
        order_unique_identifier = kwargs.get('orderUniqueIdentifier', None)
        try:
            # order_details =self.individual_order_details(order_unique_identifier)
            # if order_details['message'] == 'SUCCESS' and order_details['data'] is not None:
            Variety = kwargs.get('variety', 'NORMAL')
            resp= self._postRequest("api.order.cancel", {"variety":Variety,"orderid": appOrderID}, proxies=proxy_config, auth=proxy_auth)
            return FromAngelOneApis.cancel_order(resp, userid=self.userId, client_formal_name=self.client_formal_name)
        except:
            return []

    def ltpData(self,exchange,tradingsymbol,symboltoken):
        params={
            "exchange":exchange,
            "tradingsymbol":tradingsymbol,
            "symboltoken":symboltoken
        }
        ltpDataResponse= self._postRequest("api.ltp.data",params)
        return ltpDataResponse
    
    def order_book(self, **kwargs):
        resp=self._getRequest("api.order.book")
        return FromAngelOneApis.orderbook(resp, userid=self.userId,
                                          client_formal_name=self.client_formal_name,
                                          client_id = self.client_code)
        

    def get_trade(self, **kwargs):
        resp=self._getRequest("api.trade.book")
        return FromAngelOneApis.tradebook(resp, userid=self.userId, client_formal_name=self.client_formal_name)
    
    def get_balance(self, **kwargs):
        response= self._getRequest("api.rms.limit")
        return FromAngelOneApis.margin(response, userid=self.userId, client_formal_name=self.client_formal_name)
    
    def checkStatus(self, clientID=None, **kwargs):
        """
        Check if the user is logged in to the system for AngelOne API.
        :return: True if the user is logged in, False otherwise.
        """
        try:
            response = self._getRequest("api.rms.limit")
            if response['message'] == 'SUCCESS':
                return True
            else:
                return False
        except Exception as e:
            return False
    
    def position(self):
        positionResponse= self._getRequest("api.position")
        print("Net Position : ", positionResponse)
        return positionResponse
    
    def get_position_netwise(self, **kwargs):
        response= self._getRequest("api.position")
        return FromAngelOneApis.positions(response, userid=self.userId, client_formal_name=self.client_formal_name)


    def get_holding(self, **kwargs):
        holdingResponse= self._getRequest("api.holding")
        print("My Holdings:", holdingResponse)
        return FromAngelOneApis.holdings(holdingResponse, userid=self.userid, client_formal_name=self.client_formal_name)


    def allholding(self):
        allholdingResponse= self._getRequest("api.allholding")
        return allholdingResponse
    
    
    def convert_positions(self, exchange, symboltoken, oldproducttype, newproducttype, tradingsymbol,
                      symbolname, instrumenttype, priceden, pricenum, genden, gennum,
                      precision, multiplier, boardlotsize, buyqty, sellqty, buyamount,
                      sellamount, transactiontype, quantity, order_type):

        payload = {
            "exchange": exchange,
            "symboltoken": symboltoken,
            "oldproducttype": oldproducttype,
            "newproducttype": newproducttype,
            "tradingsymbol": tradingsymbol,
            "symbolname": symbolname,
            "instrumenttype": instrumenttype,
            "priceden": priceden,
            "pricenum": pricenum,
            "genden": genden,
            "gennum": gennum,
            "precision": precision,
            "multiplier": multiplier,
            "boardlotsize": boardlotsize,
            "buyqty": buyqty,
            "sellqty": sellqty,
            "buyamount": buyamount,
            "sellamount": sellamount,
            "transactiontype": transactiontype,
            "quantity": quantity,
            "type": order_type
        }

        # ✅ Corrected request method to POST
        response = self._postRequest("api.convert.position", payload)
        return response



    def gttCreateRule(self,createRuleParams):
        params=createRuleParams
        for k in list(params.keys()):
            if params[k] is None:
                del(params[k])

        createGttRuleResponse=self._postRequest("api.gtt.create",params)
        return createGttRuleResponse['data']['id']

    def gttModifyRule(self,modifyRuleParams):
        params=modifyRuleParams
        for k in list(params.keys()):
            if params[k] is None:
                del(params[k])
        modifyGttRuleResponse=self._postRequest("api.gtt.modify",params)
        return modifyGttRuleResponse['data']['id']
     
    def gttCancelRule(self,gttCancelParams):
        params=gttCancelParams
        for k in list(params.keys()):
            if params[k] is None:
                del(params[k])
        cancelGttRuleResponse=self._postRequest("api.gtt.cancel",params)
        return cancelGttRuleResponse
     
    def gttDetails(self,id):
        params={
            "id":id
            }
        gttDetailsResponse=self._postRequest("api.gtt.details",params)
        return gttDetailsResponse
    
    def gttLists(self,status,page,count):
        if type(status)== list:
            params={
                "status":status,
                "page":page,
                "count":count
            }
            gttListResponse=self._postRequest("api.gtt.list",params)
            return gttListResponse
        else:
            message="The status param is entered as" +str(type(status))+". Please enter status param as a list i.e., status=['CANCELLED']"
            return message

    def getCandleData(self,historicDataParams):
        params=historicDataParams
        for k in list(params.keys()):
            if params[k] is None:
                del(params[k])
        getCandleDataResponse=self._postRequest("api.candle.data",historicDataParams)
        return getCandleDataResponse
    
    def getMarketData(self,mode,exchangeTokens):
        params={
            "mode":mode,
            "exchangeTokens":exchangeTokens
        }
        marketDataResult=self._postRequest("api.market.data",params)
        return marketDataResult
    
    def searchScrip(self, exchange, searchscrip):
        params = {
            "exchange": exchange,
            "searchscrip": searchscrip
        }
        searchScripResult = self._postRequest("api.search.scrip", params)
        if searchScripResult["status"] is True and searchScripResult["data"]:
            message = f"Search successful. Found {len(searchScripResult['data'])} trading symbols for the given query:"
            symbols = ""
            for index, item in enumerate(searchScripResult["data"], start=1):
                symbol_info = f"{index}. exchange: {item['exchange']}, tradingsymbol: {item['tradingsymbol']}, symboltoken: {item['symboltoken']}"
                symbols += "\n" + symbol_info
            logger.info(message + symbols)
            return searchScripResult
        elif searchScripResult["status"] is True and not searchScripResult["data"]:
            logger.info("Search successful. No matching trading symbols found for the given query.")
            return searchScripResult
        else:
            return searchScripResult
        
    def make_authenticated_get_request(self, url, access_token):
        headers = self.requestHeaders()
        if access_token:
            headers["Authorization"] = "Bearer " + access_token
        response = requests.get(url, headers=headers)
        if response.status_code == 200:
            data = json.loads(response.text)
            return data
        else:
            logger.error(f"Error in make_authenticated_get_request: {response.status_code}")
            return None
            
    def individual_order_details(self, qParam):
        url = self._rootUrl + self._routes["api.individual.order.details"] + qParam
        try:
            response_data = self.make_authenticated_get_request(url, self.access_token)
            return response_data
        except Exception as e:
            logger.error(f"Error occurred in ind_order_details: {e}")
            return None
    
    def getMarginApi(self,params):
        marginApiResult=self._postRequest("api.margin.api",params)
        return marginApiResult
 
    def _user_agent(self):
        # return (__title__ + "-python/").capitalize() + __version__
        return ('AngelOne' + "-python/").capitalize() + '1'
        
    def get_elapsed_time(self):
        return {"ANGELONE": self._el_time}

    def get_order_status(self, orderId, clientId):
        response=self.individual_order_details(orderId)
        if response['data']['status'] == 'complete' and response['data'] is not None:
            filled_orders = [
                    {
                        'AppOrderID': response['data']['uniqueorderid'],
                        'OrderAverageTradedPrice': response['data']['averageprice'],
                        'OrderStatus': 'Filled'
                    }
                ]
            return filled_orders
        else:
            return []
        
    
    def get_order_status_v2(self, orderId, clientId):
        response=self.individual_order_details(orderId)
        if response['status'] and 'data' in response:
            order_data = response['data']
            if 'price' in order_data:
                return [{
                    'AppOrderID': order_data['orderid'],
                    'price': order_data['averageprice'],
                    'OrderStatus': order_data['orderstatus']
                }]
        return []
    
    def get_access_token_for_websocket(self):
        return {"access_token": self.access_token,
                "feed_token":self.feed_token,
                "api_key":self.api_key,
                "client_code": self.client_code}
    
    def get_ltp_data(self, exchange, scripcode, **kwargs):
        exch = ToAngelOneApis.exchangeManipulation(exchange)
        params={
            "exchange":exch,
            "tradingsymbol":self.SymbolByScripcode(int(scripcode)),
            "symboltoken":int(scripcode)
        }
        ltpDataResponse= self._postRequest("api.ltp.data",params)
        if ltpDataResponse['status'] == True:
            data = ltpDataResponse['data']
            processed_data = {
                'exchange': data['exchange'],
                'scripcode': int(data['symboltoken']),
                'ltp': int(data['ltp'] * 100),
                'close':int(data['close'] * 100)
            }
            return processed_data
    
    """**************************************************************
    this function will returns the corresponding symbol for the given input scripcode.
    500400 -> 'TATAPOWER'
    **************************************************************"""
    def SymbolByScripcode(self, scripcode:int)->str:        
        query = f"SELECT name FROM scripbook WHERE Scripcode = {scripcode};"
        with create_engine(f'sqlite:///{BASE_DIR / "db.sqlite3"}').connect() as connection:
            result = connection.execute(text(query)).scalar() 
            response = result if result else None
        return response
    
    def margin_Utilized(self, **kwargs) -> dict:
        used_percentage = kwargs.get('Percentage', None)
        ltp = kwargs.get('ltp', None)
        try:
            margin = self.get_balance()
            if isinstance(margin, dict) and len(margin) > 0:
                client_data = next(iter(margin.values()))
                available_balance = client_data.get('cashAvailable', None)
        except:
            available_balance = 'NA'
        invested_price_sum = 0
        try:
            holdings = self._getRequest("api.holding")
            if holdings.get('status') == True and holdings.get('data'):
                invested_price_sum += sum(item['quantity'] * item['averageprice'] for item in holdings['data'])

            net_margin = self._getRequest("api.position")
            if net_margin.get('status') == True and net_margin.get('data'):
                invested_price_sum += sum(float(item['netqty']) * float(item['buyavgprice']) for item in net_margin['data'])

        except Exception as e:
            print(str(e))
            invested_price_sum = 'NA'
        invested_price =round(invested_price_sum, 2) if isinstance(invested_price_sum, (int, float)) else invested_price_sum
        return {
            'broker' : self.Broker,
            'client_code': self.userid,
            'client_formal_name' : self.client_formal_name,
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
            rounded_quantity = math.floor(quantity)
            return rounded_quantity
        except:
            return 'NA'
        
    def get_quantity_of_stock(self, scripcode, exchange, **kwargs):
        quantity = 0
        try:
            holdingResponse= self._getRequest("api.holding")
            if holdingResponse['message'] == 'SUCCESS' and holdingResponse['data']:
                for holding in holdingResponse['data']:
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
    
    #Function is used to get F&O name as per required format from AngelOne
    #Required Format : NIFTY06FEB2524600CE 
    def resolve_fo_name(self, symbolName:str) ->str :        
        try:            
            parts = symbolName.strip().split()
            if len(parts) >=5:
                symbol = parts[0]
                date = parts[1].zfill(2)
                month = parts[2][:3].upper()
                year = parts[3][-2:]
                option_type = parts[4].upper()
                strike_price = parts[5].split('.')[0]
                return f"{symbol}{date}{month}{year}{strike_price}{option_type}"
            else:
                return parts[0]
        
        except (IndexError, ValueError):
            return "Invalid format"
       

       
        