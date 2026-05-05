from datetime import datetime

from DillSerializer import CustomCache
from TTTFEPS.settings import ttuser_session_key
from ltpdata.models import LTP
import concurrent.futures


class LtpData:
    def get_ltp_by_scripcode(self, scripcode):
        return LTP.objects.filter(id=scripcode).order_by('-timestamp').first()

    def _saver(self, scripcode, ltp_float):
        # ltp_fresh = LTP()
        # ltp_fresh.id = scripcode
        # ltp_fresh.timestamp = datetime.now()
        # ltp_fresh.ltp = ltp_float
        # ltp_fresh.save()
        # return {"scripcode": ltp_fresh.id, "ltp": ltp_fresh.ltp}
        return {"scripcode": scripcode, "ltp": ltp_float}

    def get_ltp(self, data: list[str]):
        obj = CustomCache.get(ttuser_session_key)

        def process_chunk(chunk):
            response = obj.ltp(chunk)
            return [self._saver(x['scripcode'], (int(x['ltp']) or int(x['close'])) / 100) for x in response if x]

        if isinstance(data, list):
            data = [{"exchange": k, "scripcode": int(v)} for x in data for k, v in x.items() if isinstance(x, dict)]

            chunks = [data[i:i + 10] for i in range(0, len(data), 10)]

            with concurrent.futures.ThreadPoolExecutor() as executor:
                futures = [executor.submit(process_chunk, chunk) for chunk in chunks]
                results = []
                for future in concurrent.futures.as_completed(futures):
                    results.extend(future.result())
                    
            return results

    # def get(self, exchange, scripcode):
    #     ltp_ = self.get_ltp([{"exchange": exchange, "scripcode": scripcode}])
    #     if ltp_:
    #         returning_ltp = ltp_['ltp']
    #         self._saver(scripcode, ltp_['ltp'])
    #     else:
    #         ltp = self.get_ltp_by_scripcode(scripcode)
    #         if ltp:
    #             returning_ltp = ltp.ltp
    #             ltp.timestamp = datetime.now()
    #             ltp.save()
    #         else:
    #             returning_ltp = 0.0
    #             self._saver(scripcode, returning_ltp)
    #     return {"exchange": exchange, "scripcode": scripcode, "ltp": returning_ltp, "timestamp": datetime.now()}
