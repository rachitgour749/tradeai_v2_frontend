from django.db import models


class ClientLoginTracker(models.Model):
    client_id = models.CharField(max_length=255, unique=True)
    last_execution_timestamp = models.DateTimeField(null=True, blank=True)

    def __str__(self):
        return f'{self.client_id} and {self.last_execution_timestamp}'


class OvernightStopLoss(models.Model):
    STATUS_CHOICES = [
        ('PENDING', 'Pending'),
        ('EXECUTED', 'Executed'),
        ('CANCELLED', 'Cancelled'),
        ('REJECTED', 'Rejected'),
        ('MODIFIED', 'Modified')

    ]

    order_id = models.CharField(max_length=100, unique=True)
    placed_at = models.DateTimeField(auto_now_add=True)
    stop_loss_price = models.FloatField()
    instrument_id = models.CharField(max_length=100)
    quantity = models.IntegerField()
    order_side = models.CharField(max_length=10)
    product_type = models.CharField(max_length=10)
    time_in_force = models.CharField(max_length=10)
    status = models.CharField(max_length=15, choices=STATUS_CHOICES, default='PENDING')
    triggered_at = models.DateTimeField(null=True, blank=True)
    executed_price = models.FloatField(null=True, blank=True)
    broker = models.CharField(max_length=50)
    client_id = models.CharField(max_length=50)
    last_updated = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'overnight_stop_loss'
