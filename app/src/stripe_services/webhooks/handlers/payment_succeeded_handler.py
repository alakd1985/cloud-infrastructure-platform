from collections.abc import Mapping
from typing import Any

from app.src.database.repositories.payment_repository import PaymentRepository


class PaymentSucceededHandler:
    """Persist successful Stripe PaymentIntent events."""

    def __init__(self, payment_repository=None):
        self.payment_repository = (
            payment_repository
            if payment_repository is not None
            else PaymentRepository()
        )

    @staticmethod
    def get_field(obj: Any, key: str) -> Any:
        """Read a field from a dictionary or Stripe object."""

        if isinstance(obj, Mapping):
            return obj.get(key)

        try:
            return obj[key]
        except (KeyError, TypeError, AttributeError):
            return getattr(obj, key, None)

    def __call__(self, event: Any):
        """Process a payment_intent.succeeded event."""

        data = self.get_field(event, "data")
        if data is None:
            raise ValueError("Stripe event data is missing")

        payment_intent = self.get_field(data, "object")
        if payment_intent is None:
            raise ValueError("PaymentIntent object is missing")

        payment_intent_id = self.get_field(payment_intent, "id")
        amount = self.get_field(payment_intent, "amount")
        amount_received = self.get_field(payment_intent, "amount_received")
        currency = self.get_field(payment_intent, "currency")
        status = self.get_field(payment_intent, "status")
        customer = self.get_field(payment_intent, "customer")

        customer_id = None
        if isinstance(customer, str):
            customer_id = customer
        elif customer is not None:
            customer_id = self.get_field(customer, "id")

        return self.payment_repository.save_payment(
            stripe_payment_intent_id=payment_intent_id,
            stripe_customer_id=customer_id,
            amount=amount,
            amount_received=amount_received if amount_received is not None else 0,
            currency=currency,
            status=status,
        )
