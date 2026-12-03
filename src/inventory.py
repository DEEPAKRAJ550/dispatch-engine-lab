from dataclasses import dataclass, field


@dataclass
class WarehouseInventory:
    """Manages available stock and active reservations per SKU."""

    sku: str
    total_stock: int
    reorder_threshold: int = 10
    _reservations: dict[str, int] = field(default_factory=dict)

    def __post_init__(self) -> None:
        if self.total_stock < 0:
            raise ValueError("total_stock cannot be negative")
        if self.reorder_threshold < 0:
            raise ValueError("reorder_threshold cannot be negative")

    @property
    def reserved_stock(self) -> int:
        return sum(self._reservations.values())

    @property
    def available_stock(self) -> int:
        """Calculate stock that is not reserved.
        It should be the total stock minus the sum of all reservations.
        """
        return self.total_stock - self.reserved_stock

    def reserve(self, order_id: str, qty: int) -> int:
        """Reserve a quantity for a given order.
        Accumulates reservations for the same order_id and ensures total reserved
        does not exceed available stock.
        """
        if not order_id or not order_id.strip():
            raise ValueError("order_id is required")
        if qty <= 0:
            raise ValueError("qty must be positive")
        # Calculate prospective total reservation for this order
        existing_qty = self._reservations.get(order_id, 0)
        new_total_for_order = existing_qty + qty
        # Determine the total reserved stock after this reservation would be applied
        prospective_reserved = self.reserved_stock - existing_qty + new_total_for_order
        if prospective_reserved > self.total_stock:
            raise ValueError(
                f"Insufficient stock for {self.sku}: requested {new_total_for_order}, available {self.total_stock - (self.reserved_stock - existing_qty)}"
            )
        # Update reservation
        self._reservations[order_id] = new_total_for_order
        # Return the new available stock after reservation
        return self.available_stock

    def release(self, order_id: str) -> int:
        """Release a reservation for the given order_id.
        Raises KeyError if the order_id does not exist.
        """
        if order_id not in self._reservations:
            raise KeyError(f"Reservation for order_id '{order_id}' not found")
        self._reservations.pop(order_id)
        return self.available_stock

    def needs_reorder(self) -> bool:
        return self.available_stock <= self.reorder_threshold