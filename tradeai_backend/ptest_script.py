import pprint
import time

import requests

uri = "http://127.0.0.1:8000"

login_for_clients = {
    "DEALERID": "CHETANT",
    # "SHAREKHAN":
    #     [{'apiKey': "DfScAGxXvLjD7nXWwQXBPSm3gjbl99MT",
    #       'secretKey': "Y6kCB5wPQUwekbRocDeI6qrv0XmPg7d1",
    #       'totp': "GDKWIIPBSGGBPFW5", 'client_code': "3737514",
    #       'password': "Sh@12345"}],

    # "MOSWAL": [
    #     {
    #         "client_code": "EAOPE1486",
    #         "password": "vipul25*",
    #         "apiKey": "7oGFLL872QkMwZF2",
    #         "dob": "25121983",
    #         "totp": "TFRNLZZP3D4XLIFTOV63OK4NJWEQPF3X"
    #     }],
"IIFL": [
    {"client_code": "ANJANROY",
     "apiKey": "cb9c0603ab886abf901784",
     "secretKey": "Kbnf376#9O"
     }]
}

# ,
# {
#     "client_code": "SRKH1206",
#     "password": "Nisha0662*",
#     "apiKey": "qvaKerEY4YkFAA3a",
#     "dob": "06051962",
#     "totp": "3OWACT4LGDI7ZR32HKM6ZA6HV2QGE6X6"
# },
# {
#     "client_code": "SRKH1201",
#     "password": "Shruti218*",
#     "apiKey": "EHcOyZC4EVGKyGUV",
#     "dob": "18051988",
#     "totp": "IFRCQ3P4BLEJU5YJRLJBL4JZDQ3JD6R6"
# }
# ,
# "IIFL": [
#     # {"client_code": "ANJANROY",
#     #  "apiKey": "cb9c0603ab886abf901784",
#     #  "secretKey": "Kbnf376#9O"
#     #  },
#     {"client_code": "ADITYARY",
#              "apiKey": "f92b7a2d584edd64336426",
#              "secretKey": "Oxyi677$vV"
#              }
# ],
# "SMC": [
#     {
#         "client_code": "MDS0002",
#         "apiKey": "0ea40abf72erdcb939432805",
#         "secretKey": "Rplg780#6p"
#     }
# ],
# "FPAISA": [
#     {"client_code": "59838361",
#             "app_source": 7149,
#             "app_name": "5P59838361",
#             "user_key": '0dBStvYM5MA6grZIRpuJGJMEyTzf760oY',
#             "user_id": 'ncDO3oXqvy2',
#             "api_password": 'Xk7NojGPjxS',
#             "password": 'Anjan@1975',
#             "email": 'anjanr@gmail.com',
#             "dob": '19750910',
#             "enc_key": 'Q75lvur0ZohWfyJChVb28WVtHU6qjI0y',
#             'pin': '123457',
#             'totp': 'GU4TQMZYGM3DCXZVKBDUWRKZ'},
# {
#     "app_name": "5P51310446",
#     "app_source": "18444",
#     "user_id": "hqVUBmtIwHV",
#     "PASSWORD": "2FsBrGxSE3N",
#     "user_key": "YHzEWK3rv05GrwXJWkutUlwe7WOnqHcA",
#     "enc_key": "8ByU8Kb0Jn2qKmAeeGIgDdVDR1hlrdW6",
#     "client_code": "51310446",
#     "pin": "210883",
#     "totp": "GUYTGMJQGQ2DMXZVKBDUWRKZ"
#
# }
# ]


req_place_order_for_clients = {
    "EAOPE1486": {
        "OrderSide": "BUY",
        "Symbol": "CENTRALBK",
        "Quantity": 2,
        "LimitPrice": 55,
        "SLTriggerPrice": 0,
        "Exchange": "NSECM",
        "LotSize": 1,
        "Scripcode": 14894,
        "ProductType": "NRML",
        "OrderType": "LIMIT",
        "OverNightSL": False
    }
}

client_ids_to_fetch_details_of = {
    'client_ids': []
}
# place_order_for_clients = {'MDS0002':
# {
#     'OrderSide': 'BUY',
#     'Symbol': 'CENTRALBK',
#     'Quantity': 1,
#     'LimitPrice': 41,
#     'SLTriggerPrice': 0.0,
#     'Exchange': 'BSECM',
#     'LotSize': 1,
#     'Scripcode': 532885,
#     "ProductType": 'NRML',
#     "OrderType": 'LIMIT'}}
# ,{
#         'OrderSide': 'BUY',
#         'Symbol': 'NIFTY 09 NOV 2023 PE 19100.00',
#         'Quantity': 1,
#         'LimitPrice': 1,
#         'SLTriggerPrice': 0.0,
#         'Exchange': 'NSEFO',
#         'LotSize': 50,
#         'Scripcode': "42636",
#         "ProductType": 'NRML',
#         "OrderType": 'LIMIT'}
# }

main_link = "http://127.0.0.1:8000"
# main_link = "http://3.6.166.159/ttt"
ltp = f'{main_link}/api/prod/ltp/'
login = f'{main_link}/api/prod/client/login/'
health = f'{main_link}/api/prod/client/health/'
ordrbk = f'{main_link}/api/prod/transactions/orderbook/'
trdrbk = f'{main_link}/api/prod/transactions/tradebook/'
margin = f'{main_link}/api/prod/client/margin/'
place_order = f'{main_link}/api/prod/order/'
modify_order = f'{main_link}/api/prod/order/'
cancel_order = f'{main_link}/api/prod/order/'
holdings = f'{main_link}/api/prod/transactions/holdings/'
day_positions = f'{main_link}/api/prod/transactions/positions/day/'
net_positions = f'{main_link}/api/prod/transactions/positions/net/'

modify_order_for_clients = {"ANJANROY": {
    "BrokerOrderId": '2500005SRKH1298',
    "UniqueIdentifier": 'TTThickC',
    "ProductType": 'DELIVERY',
    "OrderType": 'LIMIT',
    "OrderQuantity": '1',
    "DisclosedQuantity": '0',
    "LimitPrice": '42.15',
    "SLTriggerPrice": '',
    "TimeInForce": '',
    'LastUpdateDateTime': '25-Oct-2023 09:28:56',
    'TradedQuantiy': '0'
}}

print(f"LoginPOST--> ", pprint.pformat(requests.post(login, json=login_for_clients).json()['data']))
# print(f"LTP--> ", pprint.pformat(requests.get(ltp, json={
#     # "scripcode": 532885,
#     # "exchange": "BSE",
#     # "scripcodes": "NSE:26012,NSE:26000,NSE:14894"
# }).json()))

# print(f"LoginGET--> ", pprint.pformat(requests.get(login, json=login_for_clients).json()))
# exit()
# print(f"HealthGET--> ", pprint.pformat(requests.get(health).json()))
# print(f"TradeBook-->  {pprint.pformat(requests.post(trdrbk, json=client_ids_to_fetch_details_of).json())}")
# for x in range(1):
#     print(f"{x} OrderBook--> {pprint.pformat(requests.post(ordrbk, json=client_ids_to_fetch_details_of).json())}")
#     time.sleep(5)
# # print("MarginPOST--> ", pprint.pprint(requests.post(margin, json=client_ids_to_fetch_details_of).json()))
# print("HoldingsPOST--> ", pprint.pprint(requests.post(holdings, json={"client_ids": []}).json()))
# print("DayPositionsPOST--> ", pprint.pprint(requests.post(day_positions, json=client_ids_to_fetch_details_of).json()))
# print("NetPositionsPOST--> ", pprint.pprint(requests.post(net_positions, json=client_ids_to_fetch_details_of).json()))
"*****************************************************************************************************************"
# print("PlaceOrderPOST")
# pprint.pprint(requests.post(place_order, json=req_place_order_for_clients).json())
# print("TradeBookPOST--> ")
# print("ModifyOrderPUT--> ", requests.put(modify_order, json=modify_order_for_clients).json())
# print("CancelOrderDEL--> ", requests.delete(cancel_order, json=cancel_order_for_clients).json())
# creds = {"client_id": "59838361",
#          "app_source": 7149,
#          "app_name": "5P59838361",
#          "user_key": '0dBStYM5MA6grZIRpuJGJMEyTzf760oY',
#          "user_id": 'ncDO3oXqvy2',
#          "api_password": 'Xk7NojGPjxS',
#          "password": 'Anjan@1975',
#          "email": 'anjanr@gmail.com',
#          "dob": '19750910',
#          "enc_key": 'Q75lvur0ZohWfyJChVb28WVtHU6qjI0y',
#          'pin': '123457',
#          'totp': 'GU4TQMZYGM3DCXZVKBDUWRKZ'}

# obj = FPAISAClient(**creds)
# # Testing all functions except place, modify, and cancel orders
# print(obj.client_login())
# pprint.pprint(obj.get_holding())
# pprint.pprint(obj.get_position_daywise())
# pprint.pprint(obj.get_position_netwise())
# pprint.pprint(obj.get_balance())
# pprint.pprint(obj.get_trade())
# pprint.pprint(obj.order_book())
# pprint.pprint(obj.get_profile())
# # Testing place order


"""

apik = "DfScAGxXvLjD7nXWwQXBPSm3gjbl99MT"
pswd = "Share@1234"
loginuserid = "3737514"
totp = "GDKWIIPBSGGBPFW5"
sec = "Y6kCB5wPQUwekbRocDeI6qrv0XmPg7d1"
sharekhan = SharekhanConnect(apik, sec, totp, loginuserid, pswd)
sharekhan.login()



"""
