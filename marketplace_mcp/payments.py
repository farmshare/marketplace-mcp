"""
Payment integration module.

Supports:
- Stripe payments
- Crypto payments
- Payment status tracking
"""

import os
from typing import Optional
from enum import Enum
from pydantic import BaseModel


class PaymentMethod(str, Enum):
    CARD = "card"
    CRYPTO = "crypto"
    BANK = "bank"


class PaymentStatus(str, Enum):
    PENDING = "pending"
    COMPLETED = "completed"
    FAILED = "failed"
    REFUNDED = "refunded"


class PaymentIntent(BaseModel):
    """Payment intent model."""
    id: str
    order_id: str
    amount: float
    currency: str
    method: PaymentMethod
    status: PaymentStatus
    client_secret: Optional[str] = None  # For Stripe
    wallet_address: Optional[str] = None  # For crypto


class StripePayment:
    """Stripe payment processor."""
    
    def __init__(self, secret_key: str = None):
        self.secret_key = secret_key or os.getenv("STRIPE_SECRET_KEY")
        if not self.secret_key:
            raise ValueError("STRIPE_SECRET_KEY required")
    
    async def create_payment_intent(
        self, 
        amount: float, 
        currency: str,
        order_id: str,
    ) -> PaymentIntent:
        """Create Stripe payment intent."""
        # TODO: Implement with stripe library
        return PaymentIntent(
            id="pi_temp",
            order_id=order_id,
            amount=amount,
            currency=currency,
            method=PaymentMethod.CARD,
            status=PaymentStatus.PENDING,
            client_secret="pi_secret_temp",
        )


class CryptoPayment:
    """Cryptocurrency payment processor."""
    
    def __init__(self, wallet_config: dict = None):
        self.wallet = wallet_config or {}
    
    async def create_payment(
        self,
        amount: float,
        currency: str,
        order_id: str,
    ) -> PaymentIntent:
        """Create crypto payment address."""
        # TODO: Implement with crypto library
        return PaymentIntent(
            id="crypto_temp",
            order_id=order_id,
            amount=amount,
            currency=currency,
            method=PaymentMethod.CRYPTO,
            status=PaymentStatus.PENDING,
            wallet_address="0xtemp...",
        )


def get_payment_processor(method: PaymentMethod):
    """Get appropriate payment processor."""
    if method == PaymentMethod.CARD:
        return StripePayment()
    elif method == PaymentMethod.CRYPTO:
        return CryptoPayment()
    else:
        raise ValueError(f"Unsupported payment method: {method}")