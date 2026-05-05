import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'TTTFEPS.settings')
django.setup()

from websocketApp.models import WebhookDetails
from django.conf import settings

print(f"Django is using DB: {settings.DATABASES['default']['NAME']}")

try:
    count = WebhookDetails.objects.count()
    print(f"Successfully counted WebhookDetails: {count}")
except Exception as e:
    print(f"Error querying WebhookDetails: {e}")
