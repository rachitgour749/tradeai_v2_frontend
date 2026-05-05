from datetime import datetime, timedelta
import sqlite3
import time
import traceback

import pandas

import sys
from loguru import logger

logger.remove()
logger.add(sys.stdout, level="INFO",
           format="<green>{time: HH:mm:ss}</green> | <bold>{message}</bold>")


def log_response(message: str) -> None:
    logger.info(message)


class Scripbook:
    def __init__(self, DB_NAME):
        self.DB_NAME = DB_NAME

    def fetch_symbol(self, scripcode, exchange, isin, connection=None):
        try:
            # Use provided connection or create a new one
            conn = connection
            is_local_conn = False
            if conn is None:
                conn = sqlite3.connect(self.DB_NAME)
                is_local_conn = True

            try:
                if isinstance(scripcode, str):
                    query = "SELECT Scripcode, Name, Exch, ExchType, LotSize FROM scripbook WHERE Scripcode = ? AND Exch = ? AND ISIN = ?"
                    result = pandas.read_sql_query(query, conn, params=(scripcode, exchange, isin))
                    return result.to_dict(orient='records')
                elif isinstance(scripcode, list):
                    z = {}
                    for sc in scripcode:
                        z[sc] = {}
                        cursor = conn.execute(
                            "SELECT Scripcode, Name, Exch, ExchType, LotSize FROM scripbook WHERE Name = ? AND Exch = ? and ISIN = ?",
                            (sc, exchange, isin))
                        x = cursor.fetchone()
                        if x:
                            z[sc]['Scripcode'], junk, z[sc]['Exch'], z[sc]['ExchType'], z[sc]['LotSize'] = x
                    return z
            finally:
                if is_local_conn:
                    conn.close()
                    
        except sqlite3.OperationalError:
            return "Please update scripbook first."
        except Exception as e:
            return f"Error: {str(e)}"

    def fetch_data(self, symbol, exchange):
        try:
            with sqlite3.connect(self.DB_NAME) as connection:

                if isinstance(symbol, str):
                    query = f"SELECT Scripcode, Name, Exch, ExchType, LotSize FROM scripbook WHERE Name = '{symbol.upper()}' AND Exch = '{exchange}'"
                    result = pandas.read_sql_query(query, connection)
                    return result.to_json(orient='records')
                elif isinstance(symbol, list):
                    z = {}
                    for sym in symbol:
                        z[sym] = {}
                        for x in connection.execute(
                                f"SELECT Scripcode, Name, Exch, ExchType, LotSize FROM scripbook WHERE Name = '{sym.upper()}' AND Exch = '{exchange}'").fetchall():
                            z[sym]['Scripcode'], junk, z[sym]['Exch'], z[sym]['ExchType'], z[sym]['LotSize'] = x
                    return z
        except sqlite3.OperationalError:
            return "Please update scripbook first."
        else:
            return "Please provide symbol and exchange in the request body, format is {'symbol': 'CENTRALBK', 'exchange': 'N'}"

    def get_scripbook(self):

        try:
            symbolURL="http://content.indiainfoline.com/IIFLTT/Scripmaster.csv"
            cols = ['Exch', 'ExchType', 'Scripcode', 'Name', 'Series', 'Expiry', 'CpType','StrikeRate', 'ISIN', 'LotSize', 'FullName']
            scrpbook = pandas.read_csv(symbolURL, low_memory=False, usecols=cols)
            scrpbook.Name = scrpbook.Name.str.upper()
            with sqlite3.connect(self.DB_NAME) as connection:
                scrpbook.to_sql('scripbook', connection, if_exists='replace')
        except Exception:
            return traceback.format_exc()

    def update_scripbook(self):
        if self.__should_it_update():
            print("Updating Scripbook.")
            self.get_scripbook()
            self.__update_set()
        else:
            print("Scripbook is already updated.")

    def __update_set(self):
        with sqlite3.connect(self.DB_NAME) as connection:
            d = connection.execute("create table if not exists last_updated (id INTEGER PRIMARY KEY, timecol TEXT)")
            current_time = datetime.now().strftime("%d-%m-%Y %H:%M:%S")
            try:
                d.execute(f"INSERT INTO last_updated (id, timecol) VALUES (1, '{current_time}')")
            except sqlite3.IntegrityError:
                d.execute(f"UPDATE last_updated SET timecol = '{current_time}' WHERE id = 1")
            connection.commit()

    def __should_it_update(self):
        is_updated = True
        try:
            with sqlite3.connect(self.DB_NAME) as connection:
                result = connection.execute("SELECT timecol FROM last_updated where id = 1").fetchone()
                if result:
                    frmt = "%d-%m-%Y %H:%M:%S"
                    is_updated = datetime.strptime(result[0], frmt) < datetime.now() - timedelta(days=1)
        except sqlite3.OperationalError:
            pass
        return is_updated


class DictAccess:
    def __init__(self, dta):
        self.d = dta

    def __getattr__(self, name):
        return self.d[name]

    def __getitem__(self, name):
        return self.d[name]


class NError(Exception):
    pass


class ApiRateManager:
    data = dict()

    def __init__(self, ex=1):
        self.ex = ex

    def get(self, key):
        val = None
        dta = self.data.get(key)
        if dta and dta["expiry"] > time.time():
            val = dta["Limit"]
        return val

    def yellow_print(self, text):
        bold_code = "\033[1m"
        yellow_code = "\033[93m"
        reset_code = "\033[0m"
        formatted_text = f"{bold_code}{yellow_code}{text}{reset_code}"
        print(formatted_text)

    def __setting_key(self, key, limit=5):
        self.data[key] = {"Limit": limit, "expiry": time.time() + self.ex}
        return limit

    def check_api_call(self, key):
        resp_payload = self.get(key)
        if resp_payload is not None:
            limit = resp_payload
        else:
            limit = self.__setting_key(key)
        if limit == 0:
            returning_str = "Waiting for 1 seconds, limit reached."
            self.yellow_print(returning_str)
            time.sleep(1)
            limit = 5
        elif limit > 0:
            returning_str = True
            limit = limit - 1
        else:
            returning_str = True
        self.__setting_key(key, limit=limit)
        return returning_str
