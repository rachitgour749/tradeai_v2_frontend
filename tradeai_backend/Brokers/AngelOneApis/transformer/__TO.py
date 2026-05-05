


class ToAngelOneApis:
    """*****************************************************
    NORMAL: A standard market order. 
    AMO (After Market Order): An order placed after market hours. 
    STOPLOSS: A stop-loss order, triggered when the price reaches a certain level. 
    ROBO (Bracket Order): A complex order with built-in stop-loss and take-profit levels. 
    *****************************************************"""
    @staticmethod
    def get_variety(value):        
      mapping = {"MARKET": "NORMAL", "LIMIT": "NORMAL", "STOPLIMIT" : "STOPLOSS", "STOPMARKET" : "STOPLOSS"}
      return mapping.get(value.upper(), value.upper())

    """*****************************************************
    DELIVERY : Cash & Carry for equity (CNC)
    CARRYFORWARD : Normal for futures and options (NRML)
    MARGIN : Margin Delivery
    INTRADAY : Margin Intraday Squareoff (MIS)
    BO : Bracket Order (Only for ROBO)
    *****************************************************"""
    @staticmethod
    def product_type(value, exchangeSegment):
        if ('NSECM' in exchangeSegment or 'BSECM' in exchangeSegment):
            mapping = {"NRML": "DELIVERY", "MIS" : "INTRADAY", "CNC" :"DELIVERY"}
            return mapping.get(value.upper(), value.upper())
        elif ('NFO' in exchangeSegment or 'BFO' in exchangeSegment or 'NSEFO' in exchangeSegment or 'BSEFO' in exchangeSegment or 'MCX' in exchangeSegment or 'MCXFO' in exchangeSegment ):
            mapping = {"NRML": "CARRYFORWARD", "MIS" : "INTRADAY", "CNC" :"CARRYFORWARD", "DELIVERY" :"CARRYFORWARD", "MCXFO" : "MCX"}
            return mapping.get(value.upper(), value.upper())
        
    @staticmethod
    def reverse_product_type(value):        
        mapping = {"CARRYFORWARD": "DELIVERY"}
        return mapping.get(value.upper(), value.upper())
        
    @staticmethod
    def exchange(value):        
        mapping ={"NSECM":"NSE", "BSECM":"BSE", "NSEFO": "NFO", "BSEFO":"BFO","MCX":"MCX","MCXFO":"MCX", "CDS":"CDS"}     
        return mapping.get(value.upper(), value.upper())
    
    @staticmethod
    def exchangeManipulation(exc:str)->str:
        if exc == 'NSEFO':
            return 'NFO'
        elif exc == 'BSEFO':
            return 'BFO'
        elif exc == 'MCXFO':
            return 'MCX'
        else:
            return exc
        
    @staticmethod
    def variety(value:int):
        if value > 0:
            return "STOPLOSS"
        else:
            return "NORMAL"
    @staticmethod
    def order_type(value):
        mapping = {"STOPLIMIT" : "STOPLOSS_LIMIT", "STOPMARKET" : "STOPLOSS_MARKET"}
        return mapping.get(value.upper(), value.upper())