from django.contrib import admin
from .models import ClientLoginTracker, OvernightStopLoss
# Register your models here.
admin.site.register(ClientLoginTracker)
admin.site.register(OvernightStopLoss)
