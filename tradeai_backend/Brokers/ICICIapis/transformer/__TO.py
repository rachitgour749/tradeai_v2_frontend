from .__mappings import ProductType

class ToICICI:
    @staticmethod
    def exchange(value):
        value = value.upper()
        exchange = {'NSECM': 'nse', 'BSECM': 'bse', 'NSEFO':'NFO', 'BSEFO':'BFO'}
        return exchange.get(value, value.lower())
        
    @staticmethod
    def IntraOrNrml(value):
        value = value.upper()
        print("value_", value)
        validity= {'NRML': 'day', 'MIS': 'day','Options':'day','Futures':'day'}
        return validity.get(value, str(value).lower())

    @staticmethod
    def productType(value, exchange):
        value = value.upper()

        # Product mapping based on value and exchange
        product_mapping = {
            "MIS": ProductType.INTRADAY.value if exchange in ["BSEFO","NSE",'nse','bse']  else ProductType.INTRADAY.value,
            "SELLFROMDP": "SELLFROMDP",
            "BTST": "BTST",
            "NRML": ProductType.NORMAL.value if exchange in ["BSEFO","NSE",'nse','bse']  else ProductType.DELIVERY.value,
            "DELIVERY": ProductType.DELIVERY.value
        }

        product_exc = product_mapping.get(value, value)  # Get mapped product or return original value       

        # Mapping for final output
        if exchange == 'NFO':
            product_dict = {'DELIVERY': 'cash', 'INTRADAY': 'options'}
            product_type = product_dict.get(product_exc, product_exc.lower())  # Ensure string output            
        else:
            product_dict = {'DELIVERY': 'cash', 'INTRADAY': 'margin'}
            product_type = product_dict.get(product_exc, product_exc.lower())  # Ensure string output            
        # Modify product_exc based on conditions
        if product_type == 'cash' and exchange != 'nse':            
            product_type = 'options'        
        return product_type



    # nse,bse->equty->'INTRADAY':'margin'->
    # nfo,bfo,mcx->fno->'DELIVERY':'cash'-> option -> NIFTY 06 MAR 2025 CE 23250.00->INTRADAY->optionplus
    #                                                                         DELIVERY->options
    #                                     future -> NIFTY expiry_date ->INTRADAY->futurepluse
    #                                                                         DELIVERY->futures

