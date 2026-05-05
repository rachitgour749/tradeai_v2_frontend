import os
import django
import sys

sys.path.append(r"c:\Users\Lenovo\Desktop\TRADEAI_V1\tradeai_backend")
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "TTTFEPS.settings")
django.setup()

from client.models import ProxyIP

print(f"Case match srkh1515? {ProxyIP.objects.filter(client_id='srkh1515').exists()}")
print(f"Case match SRKH1515? {ProxyIP.objects.filter(client_id='SRKH1515').exists()}")
