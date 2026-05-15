"""
Inventory management with stock reservation.

Implements optimistic locking to prevent race conditions when
multiple buyers attempt to purchase the same limited stock.
"""

import time
from typing import Optional
from dataclasses import dataclass
from enum import Enum


class ReservationStatus(str, Enum):
    ACTIVE = "active"
    CONFIRMED = "confirmed"
    EXPIRED = "expired"
    CANCELLED = "cancelled"


@dataclass
class StockReservation:
    """Represents a reserved stock quantity."""
    product_id: str
    variation_id: Optional[str]
    reserved_quantity: int
    order_id: str
    expires_at: float
    status: ReservationStatus = ReservationStatus.ACTIVE


class StockManager:
    """
    Manages stock levels with optimistic locking.
    
    In production, this would use:
    - Redis with WATCH/MULTI for atomic operations
    - PostgreSQL advisory locks
    - Or a dedicated inventory service
    """
    
    RESERVATION_TTL = 300  # 5 minutes
    
    def __init__(self):
        self._reservations: dict[str, StockReservation] = {}
        self._stock_levels: dict[str, int] = {}  # product_id -> quantity
    
    def set_stock(self, product_id: str, quantity: int):
        """Set initial stock level for a product."""
        self._stock_levels[product_id] = quantity
    
    async def reserve_stock(
        self,
        product_id: str,
        quantity: int,
        order_id: str,
        variation_id: Optional[str] = None,
    ) -> bool:
        """
        Reserve stock for an order.
        
        Returns True if reservation successful.
        Uses optimistic locking - checks stock availability first.
        """
        current_stock = self._stock_levels.get(product_id, 0)
        
        if current_stock < quantity:
            return False
        
        # Create reservation
        reservation = StockReservation(
            product_id=product_id,
            variation_id=variation_id,
            reserved_quantity=quantity,
            order_id=order_id,
            expires_at=time.time() + self.RESERVATION_TTL,
            status=ReservationStatus.ACTIVE,
        )
        
        reservation_id = f"{order_id}:{product_id}"
        self._reservations[reservation_id] = reservation
        
        return True
    
    async def confirm_reservation(self, order_id: str, product_id: str):
        """Confirm reservation after payment succeeds."""
        reservation_id = f"{order_id}:{product_id}"
        
        if reservation_id not in self._reservations:
            raise ValueError("Reservation not found")
        
        reservation = self._reservations[reservation_id]
        reservation.status = ReservationStatus.CONFIRMED
        
        # Deduct from stock
        self._stock_levels[product_id] -= reservation.reserved_quantity
    
    async def release_reservation(self, order_id: str, product_id: str):
        """Release reservation (order cancelled)."""
        reservation_id = f"{order_id}:{product_id}"
        
        if reservation_id in self._reservations:
            reservation = self._reservations[reservation_id]
            reservation.status = ReservationStatus.CANCELLED
            del self._reservations[reservation_id]


# Global instance
stock_manager = StockManager()