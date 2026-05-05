import numpy
from sqlalchemy import text, create_engine
from TTTFEPS.settings import BASE_DIR


class OptxChain:
    def __init__(self, sym, ltp):
        self.sym = sym.upper()
        self.ltp = ltp
        self.strike_delta = self._get_strike_delta()
        # print(f"Strike delta for {self.sym} is {self.strike_delta}")
        self.atm = round(self.ltp / self.strike_delta) * self.strike_delta
        # optx_chain = []
        # for i in range(0, 21):
        #     optx_chain.append(self.atm - self.strike_delta * i)
        #     optx_chain.append(self.atm + self.strike_delta * i)
        # self.strikes = list(set(optx_chain))

    # def _GetFromDB(self):
    #     scripcodes = []
    #     with create_engine(f'sqlite:///{BASE_DIR / "db.sqlite3"}').connect() as connection:
    #         for strike_price in self.strikes:
    #             d = connection.execute(text(f"SELECT * FROM scripbook WHERE Name"
    #                                         f" LIKE '{self.sym}%' AND Name LIKE '%{strike_price}%';")).fetchall()
    #             if len(d) > 0:
    #                 [scripcodes.append([x][0][1:]) for x in d]
    #     return scripcodes
    #
    # def MakeChain(self):
    #     list_of_optx = self._GetFromDB()
    #     calls = [x for x in list_of_optx if x[6] == "CE"]
    #     puts = [x for x in list_of_optx if x[6] == "PE"]
    #     itm_calls = [x for x in calls if float(x[7]) < self.ltp]
    #     itm_puts = [x for x in puts if float(x[7]) > self.ltp]
    #     otm_calls = [x for x in calls if float(x[7]) > self.ltp]
    #     otm_puts = [x for x in puts if float(x[7]) < self.ltp]
    #     atm_puts = [x for x in puts if float(x[7]) == self.atm]
    #     atm_calls = [x for x in calls if float(x[7]) == self.atm]
    #     itm_puts = sorted(itm_puts, key=lambda x: float(x[7]))
    #     itm_calls = sorted(itm_calls, key=lambda x: float(x[7]))
    #     otm_puts = sorted(otm_puts, key=lambda x: float(x[7]))
    #     otm_calls = sorted(otm_calls, key=lambda x: float(x[7]))
    #     return {"itm_calls": itm_calls, "itm_puts": itm_puts, "otm_calls": otm_calls, "otm_puts": otm_puts,
    #             "atm_puts": atm_puts, "atm_calls": atm_calls}

    def _get_strike_delta(self):
        s_rates = []
        cms = f"SELECT StrikeRate FROM scripbook where Name like '{self.sym}%' and (Name like '% CE %' or  Name like '% PE %');"
        with create_engine(f'sqlite:///{BASE_DIR / "db.sqlite3"}').connect() as connection:
            d = connection.execute(text(cms)).fetchall()
            [s_rates.append(float([x][0][0])) for x in d]
            s_rates = sorted(set(s_rates))
            st = min(numpy.diff(s_rates))
            return st

