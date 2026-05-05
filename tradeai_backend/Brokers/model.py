from dataclasses import dataclass

@dataclass
class PlaceOrderResponse:
    status_description: str
    local_order_id: str
    exch_type: str
    unique_order_id: str
    message: str
