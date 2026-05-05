req_place_order_for_clients = {'MDS0002':
    {
        'OrderSide': ['BUY', 'SELL'],
        'Symbol': 'CENTRALBK',
        'Quantity': 1,
        'LimitPrice': 0.0,
        'SLTriggerPrice': 8.0,
        'Exchange': ['NSECM', "NSEFO", "NSECD"],
        'LotSize': 1,
        'Scripcode': 14894,
        "ProductType": ["CNC", "MIS", "NRML"],
        "OrderType": ["LIMIT", "MARKET", "STOPLIMIT", "STOPMARKET"]
    }
}

cancel_order_for_clients = {"MDS0002": {
    "BrokerOrderId": '',
    "UniqueIdentifier": ''
}}

modify_order_for_clients = [
    {'BrokerOrderId': int,
     "UniqueIdentifier": str,
     "ProductType": str,
     "OrderType": str,
     "Quantity": int,
     "DisclosedQuantity": int,
     "LimitPrice": float,
     "SLTriggerPrice": float,
     "TimeInForce": str,
     "ClientID": str}]

cancel_order_list = {"MDS0009":
    {
        "BrokerOrderId": "210408000000001",
        "Exchange": "NSECM",
        "ScripCode": 14894,
        "UniqueIdentifier": "210408000000001"
    }
}

cancel_all_order_list = {"MDS0009":
    {

        "Exchange": "NSECM",
        "ScripCode": 14894
    }
}
