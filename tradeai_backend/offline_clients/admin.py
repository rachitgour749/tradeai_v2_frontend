from django.contrib import admin
from .models import OfflineClient, OfflineHolding, SMTPCredentials, EmailTemplate
# Register your models here.

admin.site.register(OfflineClient)
admin.site.register(OfflineHolding)
admin.site.register(SMTPCredentials)
admin.site.register(EmailTemplate)
