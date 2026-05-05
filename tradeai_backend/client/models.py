from typing import Any
from django.db import models
from django.db.models import JSONField

class clientsDetails(models.Model):
    client_id = models.CharField(max_length=100)
    client_name = models.CharField(max_length=100, null=True, blank=True)
    broker = models.CharField(max_length=100)
    apiKey = models.CharField(max_length=100, null=True, blank=True)
    secretKey = models.CharField(max_length=100, null=True, blank=True)
    password = models.CharField(max_length=100, null=True, blank=True)
    dob = models.CharField(max_length=100, null=True, blank=True)
    totp = models.CharField(max_length=100, null=True, blank=True)
    appName = models.CharField(max_length=100, null=True, blank=True)
    appSource = models.CharField(max_length=100, null=True, blank=True)
    pin = models.CharField(max_length=100, null=True, blank=True)
    email = models.CharField(max_length=100, null=True, blank=True)
    encKey = models.CharField(max_length=100, null=True, blank=True)
    userId = models.CharField(max_length=100, null=True, blank=True)
    login_status = models.CharField(max_length=100, null=True, blank=True)
    login_message = models.TextField(null=True, blank=True)
    isActiveWebSocket = models.BooleanField(default=False)
    marketSecretKey = models.CharField(max_length=255, null=True, blank=True)
    marketApiKey = models.CharField(max_length=255, null=True, blank=True)
    consumerKey = models.CharField(max_length=255, null=True, blank=True)
    mobileNumber = models.CharField(max_length=255, null=True, blank=True)
    UCC = models.CharField(max_length=255, null=True, blank=True)
    MPIN = models.CharField(max_length=255, null=True, blank=True)

    def __str__(self):
        return self.client_id


class WatchlistMaster(models.Model):
    userId = models.CharField(max_length=10)
    watchlistId = models.AutoField(primary_key=True)
    watchlistName = models.CharField(max_length=255)
    isSelected = models.BooleanField(default=False)
    createdAt = models.DateTimeField(auto_now_add=True)
    updatedAt = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.watchlistName


class WatchlistDetails(models.Model):
    userId = models.CharField(max_length=10)
    watchlistId = models.ForeignKey(WatchlistMaster, on_delete=models.CASCADE, related_name="details")
    scripCode = models.CharField(max_length=255)
    symbolName = models.CharField(max_length=255)
    symbolValue = models.CharField(max_length=255)
    exchange = models.CharField(max_length=255)
    exchangeType = models.CharField(max_length=255)
    createdAt = models.DateTimeField(auto_now_add=True)
    updatedAt = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.symbolName
    



class ProxyIP(models.Model):
    client_id = models.CharField(max_length=100, primary_key=True)
    broker = models.CharField(max_length=100) 
    proxy_ip = models.CharField(max_length=100)
    port = models.IntegerField()
    username = models.CharField(max_length=100)
    password = models.CharField(max_length=100) 
    encrypted_data = models.TextField()




# class ProxyGlobalSetting(models.Model):
#     """
#     Single row store for global proxy mandatory toggle.
#     If proxy_mandatory is True, the code enforces proxy mandatory rules for
#     pre-defined routes (place/modify/cancel). If False, those routes are NOT mandatory.
#     """
#     proxy_mandatory = models.BooleanField(default=True)
#     updated_at = models.DateTimeField(auto_now=True)

#     def __str__(self):
#         return f"ProxyGlobalSetting(proxy_mandatory={self.proxy_mandatory})"

#     class Meta:
#         verbose_name = "Proxy Global Setting"
#         verbose_name_plural = "Proxy Global Settings"

from django.db import models

class ProxyConfig(models.Model):
    is_mandatory = models.BooleanField(default=False)   
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"Proxy Mandatory: {self.is_mandatory}"

