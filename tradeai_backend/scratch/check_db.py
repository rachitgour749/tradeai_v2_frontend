import os
import django
import sys

# Add the project directory to sys.path
sys.path.append(r"c:\Users\Lenovo\Desktop\TRADEAI_V1\tradeai_backend")

# Set up Django environment
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "TTTFEPS.settings")
django.setup()

from client.models import ProxyIP, ProxyConfig

print("--- ProxyConfig Records ---")
configs = ProxyConfig.objects.all()
if configs.exists():
    for config in configs:
        print(f"ID: {config.id}, is_mandatory: {config.is_mandatory}")
else:
    print("No ProxyConfig records found.")

print("\n--- ProxyIP Records ---")
proxies = ProxyIP.objects.all()
if proxies.exists():
    for p in proxies:
        print(f"ClientID: '{p.client_id}', IP: {p.proxy_ip}, Broker: {p.broker}")
else:
    print("No ProxyIP records found.")

client_to_check = "SRKH1515"
result = ProxyIP.objects.filter(client_id=client_to_check).first()
if result:
    print(f"\nMatch found for '{client_to_check}': {result.proxy_ip}")
else:
    print(f"\nNo match found for '{client_to_check}'")
