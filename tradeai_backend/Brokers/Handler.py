import concurrent.futures
import traceback
import logging
import datetime
import pandas
from Brokers.CliDeps import ApiRateManager, Scripbook
from .IIFLapis import IIFLClient
from .MOSWALapis import MOSWALClient
from .SMCapis import SMCClient
from .FPAISAapis import FPAISAClient
from .AngelOneApis import AngelOneClient
from .SKHANapis import SharekhanConnect
from .ICICIapis import ICICIConnect
from TTTFEPS.settings import BASE_DIR


from concurrent.futures import ThreadPoolExecutor, as_completed

logger = logging.getLogger(__name__)


class MultiBrokerHandler:
    sc = Scripbook(BASE_DIR / "db.sqlite3")

    def __init__(self, list_of_creds: dict):
        self.all_accounts = {}
        self.__all_accounts_pre = {}
        self.apilimter = ApiRateManager()
        self.unique_identifier = "Null"
        if "DEALERID" in list_of_creds:
            self.unique_identifier = list_of_creds.get("DEALERID", "Null")
            del list_of_creds["DEALERID"]

        self.list_creds = list_of_creds

        for cred in list_of_creds.get("IIFL", []):
            self.__all_accounts_pre[cred["client_code"]] = IIFLClient(**cred, source="WEBAPI")

        for cred in list_of_creds.get("SMC", []):
            self.__all_accounts_pre[cred["client_code"]] = SMCClient(**cred, source="WEBAPI")

        for cred in list_of_creds.get("MOSWAL", []):
            self.__all_accounts_pre[cred["client_code"]] = MOSWALClient(**cred, uat=False)

        for cred in list_of_creds.get("MOSWALUAT", []):
            self.__all_accounts_pre[cred["client_code"]] = MOSWALClient(**cred, uat=True)

        for cred in list_of_creds.get("FPAISA", []):
            self.__all_accounts_pre[cred["client_code"]] = FPAISAClient(**cred)

        for cred in list_of_creds.get("ANGELONE", []):
            self.__all_accounts_pre[cred["client_code"]] = AngelOneClient(**cred)

        for cred in list_of_creds.get("SHAREKHAN", []):
            self.__all_accounts_pre[cred["client_code"]] = SharekhanConnect(**cred)

        for cred in list_of_creds.get("ICICI", []):
            self.__all_accounts_pre[cred["client_code"]] = ICICIConnect(**cred)

        del list_of_creds


    # def _get_proxy_config(self, client_id):
    #     from requests.auth import HTTPProxyAuth
    #     from client.models import ProxyIP
    #     """Fetch proxy configuration for a client"""
    #     proxy_ip_data = ProxyIP.objects.filter(client_id=client_id).first()
    #     if proxy_ip_data:
    #         proxy_config = {
    #             "http": f"http://{proxy_ip_data.username}:{proxy_ip_data.password}@{proxy_ip_data.proxy_ip}:{proxy_ip_data.port}",
    #             "https": f"http://{proxy_ip_data.username}:{proxy_ip_data.password}@{proxy_ip_data.proxy_ip}:{proxy_ip_data.port}"
    #         }
    #         proxy_auth = HTTPProxyAuth(proxy_ip_data.username, proxy_ip_data.password)
    #         return proxy_config, proxy_auth, proxy_ip_data.proxy_ip
    #     return None, None, None
    



    def _get_proxy_config(self, client_id, proxy_cache=None):
        from requests.auth import HTTPProxyAuth
        from client.models import ProxyIP, ProxyConfig
        # 1. Check cached results if available
        if proxy_cache and client_id in proxy_cache:
            return proxy_cache[client_id]

        # 2. Check global toggle
        try:
            config = ProxyConfig.objects.get(id=1)
            proxy_mandatory = config.is_mandatory
        except ProxyConfig.DoesNotExist:
            proxy_mandatory = False

        # 3. Lookup ProxyIP
        proxy_ip_data = ProxyIP.objects.filter(client_id__iexact=str(client_id).strip()).first()
        
        if proxy_ip_data:
            proxy_config = {
                "http": f"http://{proxy_ip_data.username}:{proxy_ip_data.password}@{proxy_ip_data.proxy_ip}:{proxy_ip_data.port}",
                "https": f"http://{proxy_ip_data.username}:{proxy_ip_data.password}@{proxy_ip_data.proxy_ip}:{proxy_ip_data.port}"
            }
            proxy_auth = HTTPProxyAuth(proxy_ip_data.username, proxy_ip_data.password)
            return proxy_config, proxy_auth, proxy_ip_data.proxy_ip, proxy_mandatory

        return None, None, None, proxy_mandatory




    def login(self):
        self.all_accounts.clear()
        def login_account(client_code):
            accountvar = self.__all_accounts_pre[client_code]
            broker = accountvar.Broker
            try:
                resp = accountvar.client_login()
                if resp is None or resp['type'] != 'success':
                    accountvar = None
                    description = resp.get('description', "Something went wrong.")
                else:
                    description = resp.get('description', "")
            except Exception as e:
                accountvar = None
                description = str(e)
            return client_code, accountvar, broker, description

        login_results = {}

        with concurrent.futures.ThreadPoolExecutor(max_workers=100) as executor:
            futures = {executor.submit(login_account, client_code): client_code for client_code in self.__all_accounts_pre.keys()}
            for future in concurrent.futures.as_completed(futures):
                result = future.result()
                client_code, account, broker, description = result
                if account:
                    self.all_accounts[client_code] = account
                login_results[client_code] = {'account': account, 'description': description}

        response = {}
        processed_client_codes = set()

        for broker, creds_list in self.list_creds.items():
            response[broker] = []
            for cred in creds_list:
                client_code = cred['client_code']
                if client_code not in processed_client_codes:
                    if client_code in login_results:
                        account_info = login_results[client_code]
                        if account_info['account'] is not None:
                            status = "success"
                            description = account_info['description']
                        else:
                            status = "failed"
                            description = account_info['description']
                    else:
                        status = "failed"
                        description = "Client code not found in accounts."
                    response[broker].append({client_code: status, 'description': description})
                    processed_client_codes.add(client_code)

        del self.list_creds

        return response

    def update_all_clients_dict(self, new_creds: dict):
        """
        Updates the all_accounts dictionary with new client credentials and logs them in.
        """
        response = {}
        for broker, creds_list in new_creds.items():
            response[broker] = []
            for cred in creds_list:
                client_code = cred['client_code']
                if broker == "IIFL":
                    self.__all_accounts_pre[client_code] = IIFLClient(**cred, source="WEBAPI")
                elif broker == "SMC":
                    self.__all_accounts_pre[client_code] = SMCClient(**cred, source="WEBAPI")
                elif broker == "MOSWAL":
                    self.__all_accounts_pre[client_code] = MOSWALClient(**cred, uat=False)
                elif broker == "MOSWALUAT":
                    self.__all_accounts_pre[client_code] = MOSWALClient(**cred, uat=True)
                elif broker == "FPAISA":
                    self.__all_accounts_pre[client_code] = FPAISAClient(**cred)
                elif broker == "ANGELONE":
                    self.__all_accounts_pre[client_code] = AngelOneClient(**cred)
                elif broker == "SHAREKHAN":
                    self.__all_accounts_pre[client_code] = SharekhanConnect(**cred)
                elif broker == "ICICI":
                    self.__all_accounts_pre[client_code] = ICICIConnect(**cred)

                accountvar = self.__all_accounts_pre.get(client_code)
                broker = accountvar.Broker if accountvar else None
                try:
                    if accountvar:
                        resp = accountvar.client_login()
                        if resp is None or resp['type'] != 'success':
                            status = "failed"
                            description = resp['description']
                        else:
                            self.all_accounts[client_code] = accountvar
                            status = "success"
                            description = resp['description']
                    else:
                        status = "failed"
                        description = "Something went wrong."
                except Exception:
                    status = "failed"
                    description = "Something went wrong."
                
                response[broker].append({client_code: status, 'description': description})
        return response

    def checkAllClientsLoginStatus(self):
        """
        Check the login status for all clients using multi-threading.
        return: A dictionary with client codes as keys and their login status (True/False) as values.
        """
        results = []
        futures = {}
        def check_status(client_code, account):
            try:
                status = account.checkStatus(clientID=client_code)
                broker = account.Broker
                return {"client_code": client_code, "broker": broker, "status": status}
            except Exception as e:
                broker = account.Broker
                return {"client_code": client_code, "broker": broker, "status": False}
        with ThreadPoolExecutor(max_workers=100) as executor:
            for client_code, account in self.__all_accounts_pre.items():
                if client_code in self.all_accounts:
                    futures[executor.submit(check_status, client_code, account)] = client_code
            for future in as_completed(futures):
                result = future.result()
                results.append(result)
        return results

    def delete_client(self, client_code: str):
        """
        Deletes a client from the accounts.
        """
        if client_code in self.__all_accounts_pre:
            del self.__all_accounts_pre[client_code]
        if client_code in self.all_accounts:
            del self.all_accounts[client_code]
        return client_code

    def _get_batch_proxy_cache(self, client_ids):
        """Helper to fetch proxy settings for a list of clients in one go"""
        from requests.auth import HTTPProxyAuth
        from client.models import ProxyIP, ProxyConfig
        
        try:
            config = ProxyConfig.objects.get(id=1)
            if not config.is_mandatory:
                return {}
        except ProxyConfig.DoesNotExist:
            return {}

        proxy_data = ProxyIP.objects.filter(client_id__in=client_ids)
        cache = {}
        for p in proxy_data:
            p_config = {
                "http": f"http://{p.username}:{p.password}@{p.proxy_ip}:{p.port}",
                "https": f"http://{p.username}:{p.password}@{p.proxy_ip}:{p.port}"
            }
            p_auth = HTTPProxyAuth(p.username, p.password)
            cache[p.client_id] = (p_config, p_auth, p.proxy_ip, True)
        return cache

    def __tradebook(self, client_ids, proxy_cache=None):
        logger.info(f"__tradebook called for {len(client_ids)} clients")
        data = []

        def get_trade_data(client_id):
            try:
                if client_id in self.all_accounts:
                    x = self.all_accounts[client_id]
                    # Pass proxy if available
                    p_config, p_auth, _, _ = self._get_proxy_config(client_id, proxy_cache)
                    zdata = x.get_trade(clientID=client_id, proxies=p_config, auth=p_auth)
                    return zdata if zdata != "Token/Authorization not found" else []
                return []
            except Exception:
                return []

        with concurrent.futures.ThreadPoolExecutor(max_workers=100) as executor:
            results = list(executor.map(get_trade_data, client_ids))
            for z in results:
                if z: data.extend(z)
        return data

    def tradebook(self, client_ids):
        client_ids_list = [x for x in client_ids if x in self.all_accounts.keys()] if len(client_ids) > 0 else list(self.all_accounts.keys())
        cache = self._get_batch_proxy_cache(client_ids_list)
        return self.__tradebook(client_ids_list, proxy_cache=cache)

    def __orderbook(self, client_ids, proxy_cache=None):
        logger.info(f"__orderbook called for {len(client_ids)} clients")
        data = []

        def get_order_data(client_id):
            try:
                if client_id in self.all_accounts:
                    x = self.all_accounts[client_id]
                    p_config, p_auth, _, _ = self._get_proxy_config(client_id, proxy_cache)
                    zdata = x.order_book(clientID=client_id, proxies=p_config, auth=p_auth)
                    return zdata if zdata != "Token/Authorization not found" else []
                return []
            except Exception:
                return []

        with concurrent.futures.ThreadPoolExecutor(max_workers=100) as executor:
            results = list(executor.map(get_order_data, client_ids))
            for z in results:
                if z: data.extend(z)
        return data

    def orderbook(self, client_ids):
        client_ids_list = [x for x in client_ids if x in self.all_accounts.keys()] if len(client_ids) > 0 else list(self.all_accounts.keys())
        cache = self._get_batch_proxy_cache(client_ids_list)
        return self.__orderbook(client_ids_list, proxy_cache=cache)

    def __place_order(self, sl_trigger_price, price, exchange, scripcode, orderside, quantity, lotsize,
                      client_id, product_type, ordrtype, symbol, product, over_night_sl, timeinforce="DAY"):
        # from overnightsl.views import save_overnight_stop_loss
        logger.info(f"__place_order called for client_id={client_id} | Symbol={symbol} | Scripcode={scripcode} | Qty={quantity} | Price={price} | SL={sl_trigger_price} | Side={orderside}")

        self.apilimter.check_api_call(client_id)
        obj = self.all_accounts[client_id]
        proxy_config, proxy_auth, used_proxy_ip, is_mandatory = self._get_proxy_config(client_id)
        print(f"[DEBUG] _get_proxy_config returned: proxy_config={'set' if proxy_config else 'None'}, is_mandatory={is_mandatory}, used_proxy_ip={used_proxy_ip}")
 
        # --- STATIC IP ENFORCEMENT ---
        if is_mandatory and not proxy_config:
            logger.error(f"Order rejected for {client_id}: Static IP (Proxy) not configured.")
            return {
                "clientID": client_id,
                "appOrderID": None,
                "message": "Market Access Denied: Please configure a Static IP for this broker account to comply with SEBI guidelines.",
                "status": "error",
                "usedProxyIP": used_proxy_ip
            }

        # --- MARKET ORDER BYPASS LOGIC ---
        if ordrtype == 'MARKET':
             try:
                 from ltpdata.ltpcl import LtpData
                 logger.info(f"Bypassing MARKET order for {symbol} | Converting to LIMIT")
                 ltp_client = LtpData()
                 ltp_resp = ltp_client.get_ltp([{exchange: scripcode}])
                 
                 if ltp_resp and len(ltp_resp) > 0:
                     current_ltp = float(ltp_resp[0]['ltp'])
                     buffer = current_ltp * 0.005 # 0.5% buffer
                     
                     if orderside.upper() == 'BUY':
                         price = current_ltp + buffer
                     else:
                         price = current_ltp - buffer
                     
                     # Round to 0.05 tick size
                     price = round(price * 20) / 20
                     ordrtype = 'LIMIT'
                     logger.info(f"MARKET order converted to LIMIT at {price} (LTP: {current_ltp})")
                 else:
                     logger.warning(f"Could not fetch LTP for {symbol}. Proceeding with default buffer if possible or failing.")
                     # If LTP fails, we should probably fail the order rather than risking a market order rejection or bad price
                     return {
                        "clientID": client_id,
                        "appOrderID": None,
                        "message": "Bypass Failed: Could not fetch real-time price (LTP) to calculate Limit buffer.",
                        "status": "error"
                     }
             except Exception as e:
                 logger.error(f"Error in Market Order Bypass: {e}")
                 return {"clientID": client_id, "status": "error", "message": f"Bypass Error: {str(e)}"}

        ordrtype = ordrtype if ordrtype in ['MARKET', 'LIMIT', 'STOPLIMIT', 'STOPMARKET'] else None
        orderside = orderside if orderside in ['BUY', 'SELL'] else None        
        resp = obj.place_order(exchangeSegment=exchange,
                               exchangeInstrumentID=int(scripcode),
                               productType=product_type,
                               orderType=ordrtype,
                               orderSide=orderside,
                               timeInForce=timeinforce,
                               disclosedQuantity=0,
                               orderQuantity=quantity,
                               limitPrice=price,
                               stopPrice=sl_trigger_price,
                               orderUniqueIdentifier=self.unique_identifier,
                               lotsize=lotsize,
                               clientID=client_id,
                               product=product,  #Specialy for ICICI
                               symbol=symbol,
                               proxy_config=proxy_config,
                               proxy_auth=proxy_auth,)

        
        logger.info(f"Order response for {client_id}: {resp}")
        
        if resp and 'AppOrderID' in resp:
            #return {client_id: f" AppOrderID : {resp.get('AppOrderID', 'Unknown')} and Message : {resp.get('Success', {}).get('message', 'No message')}"}
            return {
                "clientID": client_id,  
                "appOrderID": resp.get('AppOrderID', 'Unknown'),
                # "message": resp.get('Success', {}).get('message', ''),
                "message": resp.get('message', ''),

                "status": resp.get('status', {}),
                "usedProxyIP": used_proxy_ip 
            }
        else:
            return{
            "clientID": client_id,
            "appOrderID": None,
            "message": resp.get('message', 'No response received') if resp else 'No response',
            "status": resp.get('status', 'error'),
            "usedProxyIP": used_proxy_ip
    }

    def place_order(self, dict_of_orders):
        logger.info("Orders going to execute : ", dict_of_orders)
        orderDetails = []
        print(f"dict_or_orders", dict_of_orders)
        order_dict = {x: y for x, y in dict_of_orders.items() if
                      (x.lower() == 'all') or (x in self.all_accounts.keys())}
        
        print(f"order_dict", order_dict)
        print(self.all_accounts)

        for y, x in order_dict.items():  
            try :
                client_id = y
                quantity = x["Quantity"]                
                sl_trigger_price = x["SLTriggerPrice"]
                price = x["LimitPrice"]
                orderside = x["OrderSide"]
                exchange = x["Exchange"]
                lotsize = x["LotSize"]               
                scripcode = x["Scripcode"]
                symbol = x["Symbol"]
                product_type = x["ProductType"]                
                ordertype = x["OrderType"]
                product = x["product"] if "product" in x else "CASH"
                over_night_sl = x["OverNightSL"]                
                if client_id.lower() == 'all':
                    for client_id, obj in self.all_accounts.items():
                        try:
                            resp = self.__place_order(sl_trigger_price, price, exchange, scripcode, orderside,
                                                    quantity, lotsize, client_id, product_type, ordertype, symbol,
                                                    product, over_night_sl)
                            if resp is not None:
                                orderDetails.append(resp)
                        except Exception as e:
                            logger.error(f"{e}")
                elif client_id in self.all_accounts:                   
                    resp = self.__place_order(sl_trigger_price, price, exchange, scripcode, orderside,
                                            quantity, lotsize, client_id, product_type, ordertype,
                                            symbol, product, over_night_sl)                    
                    if resp is not None:                        
                        orderDetails.append(resp)
                else:
                    logger.info("Client ID not found")

            except Exception as e:
                logger.error(f"An error occurred: {e}")            
        return orderDetails
    
    def __sq_place_order(self, sl_trigger_price, price, exchange, scripcode, orderside, quantity, lotsize,
                      client_id, product_type, ordrtype, symbol, product, over_night_sl, timeinforce="DAY"):
        
        logger.info(f"__sq_place_order called with: client_id={client_id}, symbol={symbol}, "
                    f"qty={quantity}, price={price}, sl_trigger={sl_trigger_price}, "
                    f"order_type={ordrtype}, order_side={orderside}, product={product}")
        self.apilimter.check_api_call(client_id)        
        obj = self.all_accounts[client_id] 

        proxy_config, proxy_auth, used_proxy_ip, is_mandatory = self._get_proxy_config(client_id)
      
        # --- STATIC IP ENFORCEMENT ---
        if is_mandatory and not proxy_config:
            logger.error(f"Square-off rejected for {client_id}: Static IP not configured.")
            return {
                "clientID": client_id,
                "appOrderID": None,
                "message": "Square-off Blocked: Configure Static IP to comply with SEBI.",
                "status": "error",
                "usedProxyIP": used_proxy_ip
            }

        # --- MARKET ORDER BYPASS LOGIC ---
        if ordrtype == 'MARKET':
             try:
                 from ltpdata.ltpcl import LtpData
                 ltp_client = LtpData()
                 ltp_resp = ltp_client.get_ltp([{exchange: scripcode}])
                 if ltp_resp and len(ltp_resp) > 0:
                     current_ltp = float(ltp_resp[0]['ltp'])
                     buffer = current_ltp * 0.005 
                     price = (current_ltp + buffer) if orderside.upper() == 'BUY' else (current_ltp - buffer)
                     price = round(price * 20) / 20
                     ordrtype = 'LIMIT'
                     logger.info(f"Square-off: MARKET converted to LIMIT at {price}")
                 else:
                     return {"clientID": client_id, "status": "error", "message": "Square-off Bypass Failed: LTP unavailable."}
             except Exception as e:
                 logger.error(f"Error in Sq Position Bypass: {e}")

        ordrtype = ordrtype if ordrtype in ['MARKET', 'LIMIT', 'STOPLIMIT', 'STOPMARKET', 'MIS'] else None
        
        orderside = orderside if orderside in ['BUY', 'SELL'] else None        
        resp = obj.square_off(exchangeSegment=exchange,
                               exchangeInstrumentID=int(scripcode),
                               productType=product_type,
                               orderType=ordrtype,
                               orderSide=orderside,
                               timeInForce=timeinforce,
                               disclosedQuantity=0,
                               orderQuantity=quantity,
                               limitPrice=price,
                               stopPrice=sl_trigger_price,
                               orderUniqueIdentifier=self.unique_identifier,
                               lotsize=lotsize,
                               clientID=client_id,
                               product=product,
                               symbol=symbol,
                               proxy_config=proxy_config,
                               proxy_auth=proxy_auth,)
    
        logger.info(f"Response from square_off for client_id {client_id}: {resp}")
        if resp and 'AppOrderID' in resp:
            return {
                "clientID": client_id,
                "appOrderID": resp.get("AppOrderID"),
                "message": resp.get("message", ""),
                "status": resp.get("status", "error"),
                "usedProxyIP": used_proxy_ip
            }
        else:
            return {
                "clientID": client_id,
                "appOrderID": None,
                "message": resp.get("message", "No response") if resp else "No response received",
                "status": "error",
                "usedProxyIP": used_proxy_ip
            }

    

    def square_off(self, dict_of_orders):       
        appordrids = []
        try:
            order_dict = {x: y for x, y in dict_of_orders.items() if
                          (str(x).lower() == 'all') or (x in self.all_accounts.keys())}
            logger.info("Items going for square off : ", order_dict)
        except Exception as e:
            logger.error("Exception in squre_off order_dict:", e)

        try:
            for y, x in order_dict.items():
                client_id = y
                quantity = x.get("Quantity", 0)
                sl_trigger_price = x.get("SLTriggerPrice", 0)
                price = x.get("LimitPrice", 0)
                orderside = x.get("OrderSide", "BUY")
                exchange = x.get("Exchange", "NSECM")
                lotsize = x.get("LotSize", 1)
                scripcode = x.get("Scripcode", 0)
                symbol = x.get("Symbol", "")
                product_type = x.get("ProductType", "CASH")
                ordertype = x.get("OrderType", "MARKET")
                product = x.get("product", "cash")
                over_night_sl = x.get("OverNightSL", "OFF")

                if str(client_id).lower() == 'all':                   
                    for client_id, obj in self.all_accounts.items():                        
                        try:
                            resp = self.__sq_place_order(sl_trigger_price, price, exchange, scripcode, orderside,
                                                         quantity, lotsize, client_id, product_type, ordertype, symbol,
                                                         product, over_night_sl)
                            
                            if resp is not None:
                                appordrids.append(resp)
                        except Exception as e:
                            logger.error(f"Error in __sq_place_order for {client_id}: {e}")
                elif client_id in self.all_accounts:                    
                    try:
                        resp = self.__sq_place_order(sl_trigger_price, price, exchange, scripcode, orderside,
                                                     quantity, lotsize, client_id, product_type, ordertype,
                                                     symbol, product, over_night_sl)
                        if resp is not None:
                            appordrids.append(resp)
                    except Exception as e:
                        logger.info(f"Error in __sq_place_order for {client_id}: {e}")
                else:
                    logger.info(f"Client ID not found: {client_id}")
                    

        except Exception as e:
            logger.error("Exception in square off ", e)
        
        return appordrids

    def __modify_order(self, app_order_id, order_unique_identifier, modified_product_type, modified_order_type,
                       modified_order_quantity, modified_disclosed_quantity, modified_limit_price, modified_stop_price,
                       modified_time_in_force, last_modified_time, traded_quantity, client_id, traded_exchange, lotsize, traded_symbol, exchange_instrument_id,variety):
        
        logger.info(f"[MODIFY_ORDER] client_id={client_id} - Modifying order with params: "
                f"AppOrderID={app_order_id}, UID={order_unique_identifier}, ProductType={modified_product_type}, "
                f"OrderType={modified_order_type}, Qty={modified_order_quantity}, DisclosedQty={modified_disclosed_quantity}, "
                f"LimitPrice={modified_limit_price}, StopPrice={modified_stop_price}, TimeInForce={modified_time_in_force}, "
                f"LastModTime={last_modified_time}, TradedQty={traded_quantity}, Exchange={traded_exchange}, "
                f"LotSize={lotsize}, Symbol={traded_symbol}, ExchInstrID={exchange_instrument_id}, Variety={variety}")
    
        obj = self.all_accounts[client_id]
        proxy_config, proxy_auth, used_proxy_ip, _ = self._get_proxy_config(client_id)

        
        resp = obj.modify_order(appOrderID=app_order_id,
                                orderUniqueIdentifier=order_unique_identifier,
                                modifiedProductType=modified_product_type,
                                modifiedOrderType=modified_order_type,
                                modifiedOrderQuantity=modified_order_quantity,
                                modifiedDisclosedQuantity=modified_disclosed_quantity,
                                modifiedLimitPrice=modified_limit_price,
                                modifiedStopPrice=modified_stop_price,
                                modifiedTimeInForce=modified_time_in_force,
                                clientID=client_id,
                                last_modified_time=last_modified_time,
                                traded_quantity=traded_quantity,
                                traded_exchange = traded_exchange,
                                lotsize=lotsize,
                                variety=variety,
                                traded_symbol= traded_symbol,
                                exchange_instrument_id = exchange_instrument_id,
                                proxy_config=proxy_config,
                                proxy_auth=proxy_auth,                                
                                )
        logger.info(f"[MODIFY_ORDER] client_id={client_id} - Response: {resp}")
        if 'AppOrderID' in resp:
            return {client_id: resp['result']['AppOrderID'], "usedProxyIP": used_proxy_ip}
        else:            
            return {client_id: resp, "usedProxyIP": used_proxy_ip}

    def modify_order(self, dict_of_orders):
        logger.info(f"[MODIFY_ORDER] Incoming dict_of_orders: {dict_of_orders}")
        order_dict = {x: y for x, y in dict_of_orders.items() if x in self.all_accounts.keys()}
        resp = []
        for y, x in order_dict.items():
            logger.info(f"[MODIFY_ORDER] Processing client_id={y} with data={x}")
            broker = self.__all_accounts_pre[y].Broker  
            traded_symbol =  x["TradedSymbol"]  
            exchange_instrument_id =  x["ExchangeInstrumentID"]     
            variety =  x["Variety"]  
            app_order_id = x["BrokerOrderId"]
            order_unique_identifier = x["UniqueIdentifier"]
            modified_product_type = x["ProductType"]
            modified_order_type = x["OrderType"]
            modified_order_quantity = x["OrderQuantity"]
            modified_disclosed_quantity = x["DisclosedQuantity"]
            modified_limit_price = x["LimitPrice"]
            modified_stop_price = x["SLTriggerPrice"]
            modified_time_in_force = x["TimeInForce"]
            last_modified_time = x['LastUpdateDateTime']
            traded_quantity = x['TradedQuantity']
            traded_exchange = x['Exchange']
            lotsize= x["LotSize"]
            client_id = y
            if client_id in self.all_accounts:
                r = self.__modify_order(app_order_id, order_unique_identifier, modified_product_type,
                                        modified_order_type, modified_order_quantity, modified_disclosed_quantity,
                                        modified_limit_price, modified_stop_price, modified_time_in_force,
                                        last_modified_time, traded_quantity, client_id, traded_exchange,lotsize,traded_symbol, exchange_instrument_id,variety)
                resp.append(r)
            else:
                logger.info("Client ID not found")
        return resp

    def cancel_order(self, dict_of_orders):
        logger.info(f"[CANCEL_ORDER] Incoming cancel requests: {dict_of_orders}")
        resp = []
        for x, y in dict_of_orders.items():
            brokerOrderId = y["BrokerOrderId"]
            identifier = y["UniqueIdentifier"]
            exchange = y.get("Exchange")
            proxy_config, proxy_auth, used_proxy_ip, _ = self._get_proxy_config(x)

            logger.info(f"[CANCEL_ORDER] Cancelling for client_id={x}, BrokerOrderID={brokerOrderId}, UID={identifier}, Exchange={exchange}")
            if x in self.all_accounts:
                r = self.all_accounts[x].cancel_order(appOrderID=brokerOrderId, orderUniqueIdentifier=identifier, exchange=exchange, proxy_config=proxy_config,
                proxy_auth=proxy_auth,)
                logger.info(f"[CANCEL_ORDER] client_id={x} - Cancel response: {r}")
                resp.append({x: r,"usedProxyIP": used_proxy_ip})
        return resp

    def cancelall_order(self, dict_of_orders):
        logger.info(f"[CANCEL_ALL_ORDER] Incoming cancel-all requests: {dict_of_orders}")
        resp = []
        for x, y in dict_of_orders.items():
            if x in self.all_accounts:
                exchange_segment, exchange_instrument_id, client_ids = y["Exchange"], y["ScripCode"], x
                proxy_config, proxy_auth, used_proxy_ip, _ = self._get_proxy_config(x)

                logger.info(f"[CANCEL_ALL_ORDER] client_id={x}, Exchange={exchange_segment}, ScripCode={exchange_instrument_id}")
                r = self.all_accounts[x].cancelall_order(exchange_segment, exchange_instrument_id,proxy_config=proxy_config,
                proxy_auth=proxy_auth,)
                logger.info(f"[CANCEL_ALL_ORDER] client_id={x} - Cancel all response: {r}")
                resp.append({x: r, "usedProxyIP": used_proxy_ip})
        return resp

    def margin(self, client_ids):
        client_ids_list = [x for x in client_ids if x in self.all_accounts.keys()] if len(client_ids) > 0 else list(
            self.all_accounts.keys())
        
        proxy_cache = self._get_batch_proxy_cache(client_ids_list)

        def get_balance_for_client(account, client_id):
            p_config, p_auth, _, _ = self._get_proxy_config(client_id, proxy_cache)
            return account.get_balance(clientID=client_id, proxies=p_config, auth=p_auth)

        with concurrent.futures.ThreadPoolExecutor(max_workers=100) as executor:
            futures = [executor.submit(get_balance_for_client, account, client_id)
                       for client_id, account in self.all_accounts.items() if client_id in client_ids_list]
            
            results = []
            for future in concurrent.futures.as_completed(futures):
                try:
                    results.append(future.result())
                except Exception as e:
                    logger.error(f"[HANDLER MARGIN] Error fetching balance: {e}")
                    # Find which client failed from the future map if needed, 
                    # but appending an empty dict is safer than crashing
                    results.append({})
            return results

    def invested_margin(self, client_ids, ltp, Percentage):
        client_ids_list = [x for x in client_ids if x in self.all_accounts.keys()] if len(client_ids) > 0 else list(
            self.all_accounts.keys())
        
        proxy_cache = self._get_batch_proxy_cache(client_ids_list)

        def get_invested_balance_for_client(account, client_id):
            p_config, p_auth, _, _ = self._get_proxy_config(client_id, proxy_cache)
            return account.margin_Utilized(clientID=client_id, ltp=ltp, Percentage = Percentage, proxies=p_config, auth=p_auth)

        with concurrent.futures.ThreadPoolExecutor(max_workers=100) as executor:
            futures = [executor.submit(get_invested_balance_for_client, account, client_id)
                    for client_id, account in self.all_accounts.items() if client_id in client_ids_list]
            results = [future.result() for future in concurrent.futures.as_completed(futures)]
            return results

    def get_stock_quantity(self, client_ids, scripcode, exchange):
        client_ids = [x for x in client_ids if x in self.all_accounts.keys()] if len(client_ids) > 0 else list(
            self.all_accounts.keys())

        def get_quantity_for_client(account, client_id):
            return account.get_quantity_of_stock(clientID=client_id, scripcode=scripcode, exchange = exchange)

        with concurrent.futures.ThreadPoolExecutor(max_workers=100) as executor:
            futures = [executor.submit(get_quantity_for_client, account, client_id)
                    for client_id, account in self.all_accounts.items() if client_id in client_ids]
            results = [future.result() for future in concurrent.futures.as_completed(futures)]
            return results
    
    def holdings(self, client_ids):
        def sym_names(holding_dict, connection=None) -> dict:
            if holding_dict is None:
                return {}
            if holding_dict.get('Broker', '').upper() not in ['IIFL', "SMC"]:
                return holding_dict
            nsesc = holding_dict.get('ExchangeNSEInstrumentId')
            bsesc = holding_dict.get('ExchangeBSEInstrumentId')
            isin = holding_dict.get('ISIN')
            rdata = self.sc.fetch_symbol(str(nsesc), exchange="N", isin=isin, connection=connection) \
                if nsesc else self.sc.fetch_symbol(bsesc, exchange="B", isin=isin, connection=connection)
            if rdata and len(rdata) == 1:
                if 'ScripName' in holding_dict:
                    del holding_dict['ScripName']
                holding_dict['ScripName'] = rdata[0]['Name']
            return holding_dict

        client_ids_list = [x for x in client_ids if x in self.all_accounts.keys()] if len(client_ids) > 0 else list(
            self.all_accounts.keys())
        
        proxy_cache = self._get_batch_proxy_cache(client_ids_list)
        
        logger.info(f"Fetching holdings for client_ids: {client_ids_list}")
        
        def get_holdings_task(account, client_id):
            import sqlite3
            p_config, p_auth, _, _ = self._get_proxy_config(client_id, proxy_cache)
            hld_resp = account.get_holding(clientID=client_id, proxies=p_config, auth=p_auth)
            
            holdings_list = []
            if isinstance(hld_resp, dict) and 'Holdings' in hld_resp:
                hldTemp = hld_resp['Holdings']
                raw_holdings = [x for v, x in hldTemp.items()]
                
                # Resolve symbol names IN PARALLEL within the thread
                with sqlite3.connect(BASE_DIR / "db.sqlite3") as conn:
                    for h in raw_holdings:
                        holdings_list.append(sym_names(h, connection=conn))
            return holdings_list

        try:
            holdings = []
            with concurrent.futures.ThreadPoolExecutor(max_workers=100) as executor:
                futures = [executor.submit(get_holdings_task, account, client_id)
                           for client_id, account in self.all_accounts.items() if client_id in client_ids_list]
                for future in concurrent.futures.as_completed(futures):
                    holdings.extend(future.result())
            
            logger.info(f"Total holdings fetched and resolved: {len(holdings)}")
            
            for holding_dict in holdings:
                holding_dict['is_online'] = True
            
            if not holdings:
                return []

            df = pandas.DataFrame(holdings)
            df.fillna("NA", inplace=True)
            df.reset_index(drop=True, inplace=True)
            return df.to_dict(orient='records')
        except Exception:
            trcbk = traceback.format_exc()
            logger.error(f'{trcbk} - {datetime.datetime.now()}')
            return []

    def positions_day(self, client_ids=[]):
        client_ids_list = [x for x in client_ids if x in self.all_accounts.keys()] if len(client_ids) > 0 else list(
            self.all_accounts.keys())
        
        proxy_cache = self._get_batch_proxy_cache(client_ids_list)

        def daywise_positions(account, _client_id):
            p_config, p_auth, _, _ = self._get_proxy_config(_client_id, proxy_cache)
            return account.get_position_daywise(clientID=_client_id, proxies=p_config, auth=p_auth)

        try:
            positions_daywise = []
            with concurrent.futures.ThreadPoolExecutor(max_workers=100) as executor:
                futures = [executor.submit(daywise_positions, account, client_id)
                           for client_id, account in self.all_accounts.items() if client_id in client_ids_list]
                [positions_daywise.extend(future.result()) for future in concurrent.futures.as_completed(futures)]
            positions_daywise = pandas.DataFrame.from_records(positions_daywise)
            data_to_print = positions_daywise.copy()
            data_to_print.fillna("NA", inplace=True)
            return data_to_print.to_dict(orient='records')
        except Exception:
            trcbk = traceback.format_exc()
            logger.error(f'{trcbk} - {datetime.datetime.now()}')            

    def positions_net(self, client_ids=[]):
        client_ids_list = [x for x in client_ids if x in self.all_accounts.keys()] if len(client_ids) > 0 else list(
            self.all_accounts.keys())
            
        proxy_cache = self._get_batch_proxy_cache(client_ids_list)

        def netwise_positions(account, _client_id):
            try:
                p_config, p_auth, _, _ = self._get_proxy_config(_client_id, proxy_cache)
                positions = account.get_position_netwise(clientID=_client_id, proxies=p_config, auth=p_auth)
                return positions if positions is not None else []
            except Exception as e:
                trcbk = traceback.format_exc()
                logger.warning(f'Error occurred for client {_client_id}: {trcbk} - {datetime.datetime.now()}')
                return []

        try:
            positions_netwise = []
            with concurrent.futures.ThreadPoolExecutor(max_workers=100) as executor:
                futures = [executor.submit(netwise_positions, account, client_id)
                           for client_id, account in self.all_accounts.items() if client_id in client_ids_list]
                [positions_netwise.extend(future.result()) for future in concurrent.futures.as_completed(futures)]

            positions_netwise = pandas.DataFrame.from_records(positions_netwise)
            data_to_print = positions_netwise.copy()
            data_to_print.fillna("NA", inplace=True)
            return data_to_print.to_dict(orient='records')
        except Exception:
            trcbk = traceback.format_exc()
            logger.warning(f'{trcbk} - {datetime.datetime.now()}')

            
    def convert_positions(self, dict_of_orders):
        result = []
        try:
            order_dict = {x: y for x, y in dict_of_orders.items() if x in self.all_accounts}

            if not order_dict:
                logger.warning("No valid clients found in request data.")
                return [{"status": "failed", "reason": "No valid clients in request"}]

            for clientcode, order_data in order_dict.items():
                try:
                    obj = self.all_accounts[clientcode]
                    broker_name = obj.Broker.upper()
                    exchange = order_data["exchange"]
                    scripcode = int(order_data.get("scripcode") or order_data.get("symboltoken"))
                    quantity = int(order_data["quantity"])
                    oldproduct = order_data.get("oldproduct", order_data.get("oldproducttype", "")).upper()
                    newproduct = order_data.get("newproduct", order_data.get("newproducttype", "")).upper()

                    if broker_name == "MOSWAL":
                        resp = obj.convert_positions(exchange, scripcode, quantity, oldproduct, newproduct)

                    elif broker_name == "ANGELONE":
                        resp = obj.convert_positions(
                            exchange=exchange,
                            symboltoken=str(scripcode),
                            oldproducttype=oldproduct,
                            newproducttype=newproduct,
                            tradingsymbol=order_data["tradingsymbol"],
                            symbolname=order_data.get("symbolname", ""),
                            instrumenttype=order_data.get("instrumenttype", ""),
                            priceden=order_data.get("priceden", "1"),
                            pricenum=order_data.get("pricenum", "1"),
                            genden=order_data.get("genden", "1"),
                            gennum=order_data.get("gennum", "1"),
                            precision=order_data.get("precision", "2"),
                            multiplier=order_data.get("multiplier", "-1"),
                            boardlotsize=order_data.get("boardlotsize", "1"),
                            buyqty=order_data.get("buyqty", "0"),
                            sellqty=order_data.get("sellqty", "0"),
                            buyamount=order_data.get("buyamount", "0"),
                            sellamount=order_data.get("sellamount", "0"),
                            transactiontype=order_data["transaction_type"].upper(),
                            quantity=quantity,
                            order_type=order_data.get("type", "DAY")
                        )

                    elif broker_name == "IIFL":
                        is_daywise = order_data.get("isDayWise", True)
                        target_qty = int(order_data.get("targetQty", quantity))
                        client_id = getattr(obj, "client_id", clientcode)
                        resp = obj.convert_positions(
                            exchange, scripcode, target_qty, is_daywise,
                            oldproduct, newproduct, clientID=client_id
                        )

                    else:
                        resp = {"client": clientcode, "status": "failed", "reason": f"Broker {broker_name} not supported"}

                    result.append(resp)

                except KeyError as ke:
                    logger.warning(f"Missing key in order for {clientcode}: {ke}")
                    result.append({"client": clientcode, "status": "failed", "reason": f"Missing key {ke}"})

                except Exception as e:
                    logger.error(f"Error converting position for {clientcode}: {e}", exc_info=True)
                    result.append({"client": clientcode, "status": "failed", "reason": str(e)})

            return result

        except Exception as e:
            logger.error(f"Exception in convert_position: {e}", exc_info=True)
            return result

    def basket_order(self, list_of_dict_of_orders):
        returning_response = []
        for dict_of_orders in list_of_dict_of_orders:            
            returning_response.append(self.place_order(dict_of_orders))
        return returning_response

    def health_status(self):
        brokers = ['MOSWAL', "IIFL", "SMC", "FPAISA", "ANGELONE", "SHAREKHAN", "ICICI"]
        futures = {}

        def get_health_status(acc):
            return acc.get_elapsed_time()

        with concurrent.futures.ThreadPoolExecutor() as executor:
            for client_id, account in self.all_accounts.items():
                if account.Broker in brokers and account.Broker not in futures.keys():                    
                    futures[account.Broker] = executor.submit(get_health_status, account)
                    brokers.remove(account.Broker)
            results = [future.result() for future in concurrent.futures.as_completed(futures.values())]
            results.extend([{b: 0} for b in brokers])
            return results

    def order_history(self, clientId, orderId):
        obj = self.all_accounts[clientId]
        returning_response = [obj.get_order_status(orderId, clientId)]
        return returning_response
    
    def order_history_v2(self, clientId, orderId):
        obj = self.all_accounts[clientId]
        returning_response = [obj.get_order_status_v2(orderId, clientId)]
        return returning_response

    @staticmethod
    def FindDiff(old: dict, new: dict):
        for k, v in old.items():
            if new[k] != v:
                logger.info(f"{k} changed from {v} to {new[k]}")

    def ltp(self, list_of_dict_of_exch_scripcode):
        v = None
        for k, v in self.all_accounts.items():
            if v.Broker in ['MOSWAL', 'ANGELONE']:
                break
            else:
                v = None
        if not v:
            return []
        if len(self.all_accounts.keys()) > 0 and list_of_dict_of_exch_scripcode:
            return [v.get_ltp_data(**x) for x in list_of_dict_of_exch_scripcode]
        else:
            z = []
            [z.extend(v.get_index_data(exchange=x)) for x in ['NSE', "BSE"]]
            return z

    def overnight_stoploss_manager(self):
        holdings = self.holdings([])
        orderbook = self.orderbook([])
        tradebook = self.tradebook([])        

    def otp_provider(self, otps):       
        for k, v in otps.items():
            for array in v:
                for objs in self.all_accounts.values():
                    if objs.Broker.upper() == k.upper() and objs.client_code == array.get('client_code', None):
                        try:
                            objs.set_otp(v)
                        except Exception as e:
                            logger.error(e)
