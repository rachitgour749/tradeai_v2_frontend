from .models import OvernightStopLoss
from django.utils import timezone


def save_overnight_stop_loss(AppOrderID, stopPrice, exchangeInstrumentID,
                             orderQuantity, orderSide, productType, timeInForce, **kwargs):
    status = kwargs.get('status', 'PENDING')
    broker = kwargs.get('broker', '')
    client_id = kwargs.get('client_id', '')
    try:
        overnight_stop_loss = OvernightStopLoss(
            order_id=AppOrderID,
            placed_at=timezone.now(),
            stop_loss_price=stopPrice,
            instrument_id=exchangeInstrumentID,
            quantity=int(orderQuantity),
            order_side=orderSide,
            product_type=productType,
            time_in_force=timeInForce,
            status=status,
            broker=broker,
            client_id=client_id,
        )
        overnight_stop_loss.save()
    except Exception as e:
        print(f"Error saving OvernightStopLoss: {e}")


class ON:
    def __init__(self, model):
        self.model = model

    def remaining_qty_less_but_not_zero(self, **kwargs):
        pass

    def remaining_qty_is_zero(self, **kwargs):
        pass

    def remaining_qty_is_equal(self, **kwargs):
        pass

    def ltp_hit_sltrigger(self, **kwargs):
        pass

    def run(**kwargs):
        pass
