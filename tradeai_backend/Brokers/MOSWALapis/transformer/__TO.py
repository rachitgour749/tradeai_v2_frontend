from .__mappings import ProductType


class ToMOSWAL:
    @staticmethod
    def product_type(value, exch):
        value = value.upper()
        product_mapping = {
            "MIS": ProductType.VALUEPLUS.value,
            "SELLFROMDP": "SELLFROMDP",
            "BTST": "BTST",
            "NRML": ProductType.NORMAL.value if exch=="BSEFO" else ProductType.DELIVERY.value,
            "DELIVERY": ProductType.DELIVERY.value
        }
        return product_mapping.get(value, value)


    @staticmethod
    def order_type(value):
        value = value.upper()
        order_mapping = {
            "LIMIT": "LIMIT",
            "MARKET": "MARKET",
            "STOPLIMIT": "STOPLOSS",
            "STOPMARKET": "STOPLOSS"
        }
        return order_mapping.get(value, value)
        value = value.upper()
        order_mapping = {
            "LIMIT": "LIMIT",
            "MARKET": "MARKET",
            "STOPLIMIT": "STOPLOSS",
            "STOPMARKET": "STOPLOSS"
        }
        return order_mapping.get(value, None)


    # @staticmethod
    # def modify_order(appOrderID, orderUniqueIdentifier,
    #                  modifiedProductType, modifiedOrderType,
    #                  modifiedOrderQuantity, modifiedDisclosedQuantity,
    #                  modifiedLimitPrice, modifiedStopPrice,
    #                  modifiedTimeInForce, clientID,
    #                  last_modified_time, traded_quantity):
    #
    #     unique_order_id = appOrderID
    #     new_order_type = modifiedOrderType
    #     new_quantity_in_lot = modifiedOrderQuantity
    #     new_price = modifiedLimitPrice
    #     new_trigger_price = modifiedStopPrice
    #     last_modified_time = last_modified_time
    #     qty_traded_today = 0
    #     new_order_duration = 'DAY'
