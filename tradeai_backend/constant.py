from types import MappingProxyType

# Define a constant dictionary (mutable version)
BROKER_WISE_CODE = {
    "IIFL":{
        "PRODUCT_TYPE" :[
                            { "EQUITY" : {"INTRADAY": "MIS", "DELIVERY":"CNC"}},
                            { "FO" : {"INTRADAY": "MIS", "DELIVERY":"NRML"}},                                                      
                        ],
        "DELIVERY_TYPE" :{"MARKET" :"MARKET", "LIMIT" : "LIMIT", "SLM": "STOP-LOSS", "SLL": "STOP-LOSS"}
    },

    "MOSWAL":{
        "PRODUCT_TYPE" :[
                            { "EQUITY" : {"INTRADAY": "MIS", "DELIVERY":"CNC"}},
                            { "FO" : {"INTRADAY": "MIS", "DELIVERY":"NRML"}},                            
                        ],
        "DELIVERY_TYPE" :{}
    }      
}

# Optional: Use MappingProxyType to make it immutable
BROKER_WISE_CODE_DICT = MappingProxyType(BROKER_WISE_CODE)
