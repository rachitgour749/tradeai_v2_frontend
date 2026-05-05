from django.db import models

class OrderEvent(models.Model):
    event_id = models.AutoField(primary_key=True)
    uploaded_at = models.DateTimeField(auto_now_add=True)
    uploaded_by = models.CharField(max_length=100, blank=True, null=True)
    total_orders = models.IntegerField(default=0)

    def __str__(self):
        return f"Event {self.event_id} @ {self.uploaded_at}"


class OrderRecord(models.Model):
    event = models.ForeignKey(OrderEvent, on_delete=models.CASCADE, related_name='orders')
    client_id = models.CharField(max_length=100)
    symbol = models.CharField(max_length=100)
    exchange = models.CharField(max_length=10)
    scripcode = models.IntegerField()
    order_side = models.CharField(max_length=10)
    order_type = models.CharField(max_length=20)
    quantity = models.IntegerField()
    price = models.FloatField()
    sl_trigger_price = models.FloatField(null=True, blank=True)
    product_type = models.CharField(max_length=20)
    status = models.CharField(max_length=20, default='pending')  
    message = models.TextField(null=True, blank=True)
    app_order_id = models.CharField(max_length=100, null=True, blank=True)
    placed_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.client_id} - {self.symbol} ({self.status})"
