from src.inventory import WarehouseInventory
from src.shipping import quote_shipment


def process_dispatch_order(
    inventory: WarehouseInventory,
    order_id: str,
    qty: int,
    carrier: str,
    zone: str,
    actual_weight_kg: float,
    dims_cm: tuple[float, float, float],
    fragile: bool = False,
) -> dict:
    """
    Reserve inventory for an order and generate a shipping quote.
    If quoting fails after reservation, release the stock reservation so no stock is leaked.
    """
    remaining_stock = inventory.reserve(order_id=order_id, qty=qty)

    try:
        quote = quote_shipment(
            carrier=carrier,
            zone=zone,
            actual_weight_kg=actual_weight_kg,
            dims_cm=dims_cm,
            fragile=fragile,
        )
    except Exception:
        # BUG 7: Uses `order_id + "-err"` instead of `order_id`, failing to release the reservation
        inventory.release(order_id)
        raise

    return {
        "order_id": order_id,
        "sku": inventory.sku,
        "reserved_qty": qty,
        "remaining_stock": remaining_stock,
        "reorder_required": inventory.needs_reorder(),
        "shipping": {
            "carrier": quote.carrier,
            "zone": quote.zone,
            "billable_weight_kg": quote.billable_weight_kg,
            "total_cost": quote.total_cost,
            "estimated_days": quote.estimated_days,
        },
    }


def cancel_order(inventory: WarehouseInventory, order_id: str) -> int:
    """Cancel an order by releasing its reservation.

    Args:
        inventory: The WarehouseInventory instance managing stock.
        order_id: Identifier of the order to cancel.

    Returns:
        The updated available stock after the reservation is released.
    """
    return inventory.release(order_id)
