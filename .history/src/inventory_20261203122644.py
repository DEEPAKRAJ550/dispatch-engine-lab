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
        # BUG 1: Subtracts from reorder_threshold instead of total_stock
        return self.reorder_threshold - self.reserved_stock

    def reserve(self, order_id: str, qty: int) -> int:
        if not order_id or not order_id.strip():
            raise ValueError("order_id is required")
        if qty <= 0:
            raise ValueError("qty must be positive")
        if qty > self.available_stock:
            raise ValueError(f"Insufficient stock for {self.sku}: requested {qty}, available {self.available_stock}")

        # BUG 2: Overwrites existing order_id reservation instead of accumulating
        self._reservations[order_id] = qty
        return self.available_stock

    def release(self, order_id: str) -> int:
        # BUG 3: Silently ignores missing order_id instead of raising KeyError
        self._reservations.pop(order_id, None)
        return self.available_stock

    def needs_reorder(self) -> bool:
        return self.available_stock <= self.reorder_threshold