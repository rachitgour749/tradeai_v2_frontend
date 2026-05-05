Moswal = [
    {
        "exchange": "NSE",
        "clientcode": "SRKH1201",
        "productname": "DELIVERY",
        "symboltoken": 1624,
        "symbol": "IOC EQ",
        "buyquantity": 2,
        "buyamount": 355.85,
        "sellquantity": 0,
        "sellamount": 0,
        "daybuyquantity": 2,
        "daybuyamount": 355.85,
        "daysellquantity": 0,
        "daysellamount": 0,
        "LTP": 179.7,
        "marktomarket": 0,
        "bookedprofitloss": 0,
        "cfbuyquantity": 0,
        "cfbuyamount": 0,
        "cfsellquantity": 0,
        "cfsellamount": 0,
        "actualbookedprofitloss": 0,
        "actualmarktomarket": 0,
        "series": "EQ",
        "expirydate": "0",
        "strikeprice": 0,
        "optiontype": "EQ"
    },
    {
        "exchange": "NSE",
        "clientcode": "SRKH1201",
        "productname": "VALUEPLUS",
        "symboltoken": 1624,
        "symbol": "IOC EQ",
        "buyquantity": 2,
        "buyamount": 355.45000000000005,
        "sellquantity": 2,
        "sellamount": 359.4,
        "daybuyquantity": 2,
        "daybuyamount": 355.45000000000005,
        "daysellquantity": 2,
        "daysellamount": 359.4,
        "LTP": 179.7,
        "marktomarket": 0,
        "bookedprofitloss": 3.949999999999932,
        "cfbuyquantity": 0,
        "cfbuyamount": 0,
        "cfsellquantity": 0,
        "cfsellamount": 0,
        "actualbookedprofitloss": 3.95,
        "actualmarktomarket": 0,
        "series": "EQ",
        "expirydate": "0",
        "strikeprice": 0,
        "optiontype": "EQ"
    },
    {
        "exchange": "NSEFO",
        "clientcode": "SRKH1201",
        "productname": "NORMAL",
        "symboltoken": 35727,
        "symbol": "NIFTY 22-Feb-2024 PE 21900",
        "buyquantity": 50,
        "buyamount": 1500,
        "sellquantity": 50,
        "sellamount": 3500,
        "daybuyquantity": 50,
        "daybuyamount": 1500,
        "daysellquantity": 50,
        "daysellamount": 3500,
        "LTP": 0.05,
        "marktomarket": 0,
        "bookedprofitloss": 2000,
        "cfbuyquantity": 0,
        "cfbuyamount": 0,
        "cfsellquantity": 0,
        "cfsellamount": 0,
        "actualbookedprofitloss": 2000,
        "actualmarktomarket": 0,
        "series": "PE",
        "expirydate": "22-Feb-2024",
        "strikeprice": 21900,
        "optiontype": "PE"
    }
]

def calculate_pnl(ltp=None, buy_price=None, sell_price=None,
                  buy_qty=None, sell_qty=None):
    if buy_qty > sell_qty:
        mtm = ((ltp - buy_price) * (buy_qty - sell_qty))
        realised_pnl = (sell_price - buy_price) * sell_qty
        unrealised_pnl = mtm - realised_pnl

    elif buy_qty == sell_qty:
        unrealised_pnl = 0
        realised_pnl = (sell_price - buy_price) * sell_qty
        mtm = realised_pnl + unrealised_pnl

    else:
        realised_pnl = (sell_price - buy_price) * buy_qty
        unrealised_pnl = (buy_qty - sell_qty) * (ltp - sell_price)
        mtm = realised_pnl + unrealised_pnl
    mtm = round(mtm, 4) if abs(mtm) != 0 else 0
    unrealised_pnl = round(unrealised_pnl, 4) if abs(unrealised_pnl) != 0 else 0
    realised_pnl = round(realised_pnl, 4) if abs(realised_pnl) != 0 else 0
    return mtm, unrealised_pnl, realised_pnl

for x in Moswal:
    byamount = x['buyamount']/x['buyquantity'] if x['buyquantity'] else 0
    slamount = x['sellamount']/x['sellquantity'] if x['sellquantity'] else 0
    mtm, urpnl, rpnl = calculate_pnl(ltp=x['LTP'], buy_price=byamount, sell_price=slamount,
                                     buy_qty=x['buyquantity'], sell_qty=x['sellquantity'])
    x['mtm'] = mtm
    x['unrealized_pnl'] = urpnl
    x['realized_pnl'] = rpnl
    print(x)
