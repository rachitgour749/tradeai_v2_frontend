from django.db import models
from django.utils import timezone

class WebhookDetails(models.Model):
    """
    Model for storing webhook details.
    """

    webhook_title = models.CharField(max_length=255)
    webhook_unique_code = models.CharField(max_length=255, unique=True)
    order_validity = models.PositiveIntegerField()
    ORDER_SIDE_CHOICES = (
        ('SELL', 'SELL'),
        ('BUY', 'BUY'),
    )
    order_side = models.CharField(max_length=10, choices=ORDER_SIDE_CHOICES)
    ORDER_TYPE_CHOICES = (
        ('MARKET', 'MARKET'),
        ('LIMIT', 'LIMIT'),
    )
    order_type = models.CharField(max_length=10, choices=ORDER_TYPE_CHOICES)
    PRODUCT_TYPE_CHOICES = (
        ('MIS', 'MIS'),
        ('NRML', 'NRML'),
    )
    product_type = models.CharField(max_length=10, choices=PRODUCT_TYPE_CHOICES)
    limit_price = models.FloatField(blank=True, null=True)
    is_active = models.BooleanField(blank=True, null=True,default=True)
    trading_json = models.JSONField(null=True, blank=True)
    group_name = models.CharField(max_length=50, blank=True, null=True)
    received_at = models.DateTimeField(default=timezone.now)
    def __str__(self):
        return f"{self.webhook_title} ({self.order_side}, {self.order_type})"
    

class ClientDetails(models.Model):
    """
    Model for storing client IDs and their associated quantities.
    """

    client_id = models.CharField(max_length=255)
    quantity = models.PositiveIntegerField()

    webhook_details = models.ForeignKey(WebhookDetails, on_delete=models.CASCADE, null=True)

    def __str__(self):
        return f"{self.webhook_details.webhook_title} - {self.client_id}"
    
class WebhookOrderDetails(models.Model):
    """
    Model for storing trading json for one webhook_details, this model use for maintain history.
    """
    webhook_details = models.ForeignKey(WebhookDetails, on_delete=models.CASCADE)
    trading_json = models.JSONField()
    created_at = models.DateTimeField(default=timezone.now)

    def __str__(self):
        readable_created_at = self.created_at.strftime("%Y-%m-%d %H:%M:%S")
        return f"{self.webhook_details.webhook_title} - {readable_created_at}"