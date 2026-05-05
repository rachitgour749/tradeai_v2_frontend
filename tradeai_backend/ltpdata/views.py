from django.http import JsonResponse
from django.utils.decorators import method_decorator
from django.views.decorators.csrf import csrf_exempt
from rest_framework.views import APIView
import datetime
from .models import LTP
from .ltpcl import LtpData
from rest_framework.decorators import api_view


class LTPView(APIView):
    @method_decorator(csrf_exempt)
    def dispatch(self, *args, **kwargs):
        return super().dispatch(*args, **kwargs)

    def post(self, request, *args, **kwargs):
        try:
            scripcode = request.data.get('scripcode')
            exchange = request.data.get('exchange')
            scripcodes = request.data.get('scripcodes')
            if isinstance(scripcodes, list):
                seen = set()
                scripcodes_new = [
                    item for item in scripcodes
                    if tuple(item.items()) not in seen and not seen.add(tuple(item.items()))
                ]
                return JsonResponse({'data': LtpData().get_ltp(scripcodes_new)}, status=200)
            elif scripcode and exchange:
                return JsonResponse({'data': LtpData().get_ltp([{"scripcode": scripcode, "exchange": exchange}])}, status=200)
            else:
                return JsonResponse({'error': 'Invalid Request'}, status=400)
        except:
            return JsonResponse({'error': 'Invalid Request'}, status=400)

    def get(self, request, *args, **kwargs):
        return JsonResponse({'data': LtpData().get_ltp([])}, status=200)
    

def Ltp_with_scripcode(scripcodes):
        try:
            if isinstance(scripcodes, list):
                ltp_data = LtpData().get_ltp(scripcodes)
                return ltp_data
            else:
                return []
        except Exception as e:
            return {'error': str(e)}, 400
        
from .Connect import XTSConnect
import json
@api_view(['POST'])
def connect_xts_view(request):
    if request.method == 'POST':
        API_KEY = "bbd74ee715e0d00045e977"
        API_SECRET = "Kdkx120@dU"
        source = "WEBAPI"

        xt = XTSConnect(API_KEY, API_SECRET, source)
        response = xt.marketdata_login()

        # set_marketDataToken = response['result']['token']
        # set_muserID = response['result']['userID']
        instruments = request.data.get('instruments', [])
        response_ltp = xt.get_quote(
            Instruments=instruments,
            xtsMessageCode=1512,
            publishFormat='JSON')
        list_quotes_data = []
        for quote in response_ltp['result']['listQuotes']:
            list_quotes_data.append(json.loads(quote))

        # Construct JSON response containing only listQuotes data
        json_response = {
            "ltp_data": list_quotes_data
        }

        return JsonResponse(json_response)
    else:
        return JsonResponse({"error": "Only POST requests are allowed."}, status=405)
    

def ltp(res)->int:
        if isinstance(res, list) and len(res) > 0:
            ltp = res[0].get('ltp')
            return ltp
        else:
            return 0