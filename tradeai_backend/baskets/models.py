from django.db import models
from django.utils import timezone
from django.utils.timezone import now


class BasketDetail(models.Model):
    basket_id = models.IntegerField(primary_key=True)
    stock_name = models.CharField(max_length=15)
    weightage = models.FloatField()
    created_by = models.CharField(max_length=20)
    created_date = models.DateTimeField(default=timezone.now)
    modified_by = models.CharField(max_length=20, null=True)
    modified_date = models.DateTimeField(default=timezone.now,null=True)

    class Meta:
        db_table = "basket_detail"


class BasketWithClient(models.Model):
    basket_id = models.IntegerField()
    client_id = models.IntegerField()
    quantity = models.IntegerField()
    in_multiple_of = models.IntegerField(default=1)
    created_by = models.CharField(max_length=20)
    created_date = models.DateTimeField()
    modified_by = models.CharField(max_length=20, null=True)
    modified_date = models.DateTimeField(null=True)

    class Meta:
        unique_together = ('basket_id', 'client_id')
        db_table = 'basket_with_client'


class BasketMaster(models.Model):
    status_choices = [
        ('draft', 'Draft'),
        ('pending', 'Pending'),
        ('executed', 'Executed'),
        ('running', 'Running'),
        ('closed', 'Closed'),
    ]
    type_choices = [
        ('cashAndEquity', 'Cash and Equity'),
        ('futureAndOptions', 'Future and Options'),
        ('newBasketType', 'New Basket Type')
    ]

    name = models.CharField(max_length=100, unique=True)
    weightage = models.FloatField(blank=True, null=True)
    weightage_type = models.CharField(max_length=20, blank=True, null=True)
    used_margin = models.FloatField(blank=True, null=True)
    created_by = models.CharField(max_length=20)
    created_date = models.DateTimeField()
    modified_by = models.CharField(max_length=20, null=True)
    modified_date = models.DateTimeField(null=True)
    status = models.CharField(max_length=20, choices=status_choices, default='draft')
    type = models.CharField(max_length=20, choices=type_choices, default='cashAndEquity')
    basket_type = models.CharField(max_length=20, choices=type_choices,null=False, default='cashAndEquity')  # New field added
     # New fields added
    is_spread_limit_set = models.BooleanField(default=False)  # Boolean field for spread limit status
    spread_limit = models.FloatField(null=True, blank=True)  # Float field for spread limit value
    # Time_delay = models.IntegerField(default=0)  # New field for time delay in seconds
    item_order_type = models.CharField(max_length=20, default = 'MARKET')
    limit_price = models.FloatField(null =True, blank=True, default = 0)
    def __str__(self):
        return self.name

    class Meta:
        db_table = 'basket_master'


class BasketOrder(models.Model):
    basket_master = models.ForeignKey(BasketMaster, on_delete=models.CASCADE,related_name='basket_orders')
    client_id = models.CharField(max_length=20)
    # Order details
    order_side = models.CharField(max_length=10)
    symbol = models.CharField(max_length=50)
    quantity = models.IntegerField()
    limit_price = models.FloatField()
    sl_trigger_price = models.FloatField()
    exchange = models.CharField(max_length=20)
    lot_size = models.IntegerField()
    scrip_code = models.IntegerField()
    product_type = models.CharField(max_length=10)
    order_type = models.CharField(max_length=10)
    OrderId = models.CharField(max_length=50, null=True)
    LTP = models.FloatField(null=True)
    buy_price = models.FloatField(null=True, blank=True)

    def __str__(self):
        return f'{self.basket_master.name} - {self.client_id}'

    class Meta:
        db_table = 'basket_order'


"""


    def save(self,  *args, **kwargs):
        if not self.user_id or str(self.parent_user_id) not in self.user_id:
            self.user_id = f"{self.parent_user_id}-{self.child_user_id}"
        self.last_updated = datetime.datetime.now()
        super().save(*args, **kwargs)

"""

class BasketStockDetail(models.Model):
    EXCHANGE_CHOICES = (
        ('NSE', 'NSE'),
        ('BSE', 'BSE'),
        ('MCXFO', 'MCXFO'),
        ('NSEFO', 'NSEFO'),
        ('BSEFO', 'BSEFO'),
        ('MCX', 'MCX'),
    )

    PRODUCT_TYPE_CHOICES = (
        ('MIS', 'MIS'),
        ('NRML', 'NRML'),
    )

    ORDER_SIDE_CHOICES = (
        ('SELL', 'SELL'),
        ('BUY', 'BUY'),
    )

    basket_master = models.ForeignKey(BasketMaster, on_delete=models.CASCADE,related_name='basket_stock')
    item_symbol = models.CharField(max_length=255)
    item_scrip_code = models.IntegerField()
    item_exchange = models.CharField(max_length=255, choices=EXCHANGE_CHOICES, default = 'NSEFO')
    item_product_type = models.CharField(max_length=255, choices=PRODUCT_TYPE_CHOICES)
    item_order_side = models.CharField(max_length=255, choices=ORDER_SIDE_CHOICES)
    item_lot_quantity = models.IntegerField(null =True, blank=True, default = 1)
    item_lot_size = models.IntegerField(null =True, blank=True, default = 0)
    item_ltp = models.FloatField(null =True, blank=True, default = 0)
    created_at = models.DateTimeField(default=now)
    updated_at = models.DateTimeField(default=now)
    item_order_type = models.CharField(max_length=20, default = 'MARKET')
    limit_price = models.FloatField(null =True, blank=True, default = 0)

    def __str__(self):
        return f'{self.basket_master.name} - {self.item_symbol} - {self.item_scrip_code} - {self.item_order_side}'



class BasketInstance(models.Model):
    STATUS = (
        ('running', 'Running'),
        ('closed', 'Closed'),
        ('initiated', 'Initiated'),
        ('pending', 'Pending')
    )

    basket_master = models.ForeignKey(BasketMaster, on_delete=models.CASCADE, related_name='client_instance')
    is_excute = models.IntegerField(default=0)
    status = models.CharField(max_length=255, choices=STATUS, default='initiated')
    multiply_of = models.IntegerField(default=1)
    client_id = models.CharField(max_length=255)
    client_name = models.CharField(max_length=255, null=True, blank=True)
    is_squareof = models.BooleanField(default=False)
    created_at = models.DateTimeField(default=now)
    updated_at = models.DateTimeField(default=now)
    item_order_type = models.CharField(max_length=20, default='LIMIT')
    limit_price = models.FloatField(null=True, blank=True, default=0)

    def get_stock_details(self):
        stock = BasketStockDetail.objects.first()       
        return stock

    def __str__(self):
        return f'{self.basket_master.name}-{self.client_id}'


class BasketInstanceDetails(models.Model):
    basket_master = models.ForeignKey(BasketMaster, on_delete=models.CASCADE,related_name='basket_master_Instance_details', null =True, blank=True)
    BasketInstance = models.ForeignKey(BasketInstance, on_delete=models.CASCADE, related_name='basket_instance')
    item_symbol = models.CharField(max_length=255, null =True, blank=True)
    item_scrip_code = models.IntegerField(null =True, blank=True)
    item_exchange = models.CharField(max_length=255, default = 'NSE')
    item_product_type = models.CharField(max_length=255, default = 'NRML')
    item_order_side = models.CharField(max_length=255, null =True, blank=True)
    item_lot_size = models.IntegerField(null =True, blank=True, default = 0)
    # BasketStockDetail = models.ForeignKey(BasketStockDetail, on_delete=models.CASCADE, related_name = 'basket_stock_detail')
    ltp = models.FloatField(null =True, blank=True)
    item_lot_quantity = models.IntegerField(null =True, blank=True)
    buy_price = models.FloatField(null =True, blank=True)
    order_id = models.CharField(max_length=255, null = True, blank=True)
    limit_price = models.FloatField(null = True, blank=True)
    sl_trigger_price = models.FloatField(null = True, blank=True)
    order_status = models.CharField(max_length=255, default = 'Pending')

    is_squareof = models.BooleanField(default=False)
    squareof_order_id = models.CharField(max_length=255, blank=True, null=True, default='')
    squareof_price = models.FloatField(null=True, blank=True)
    squareof_status = models.CharField(max_length=255, blank=True, null=True, default='')
    created_at = models.DateTimeField(default=now)
    updated_at = models.DateTimeField(default=now)
    item_order_type = models.CharField(max_length=20, default = 'MARKET')

    def __str__(self):
        return f'{self.BasketInstance.client_id}-{self.order_id}'



