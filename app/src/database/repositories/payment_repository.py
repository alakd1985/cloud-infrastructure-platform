
from datetime import datetime, timezone
from typing import Optional

from sqlalchemy import func, select
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.orm import sessionmaker

from app.src.database.database import SessionLocal
from app.src.database.models.payment import Payment


class PaymentRepository:
    """Handles persistent Stripe payment records in PostgreSQL."""

    def __init__(self, session_factory: sessionmaker = SessionLocal):
        self.session_factory = session_factory

    def save_payment(
        self,
        stripe_payment_intent_id: str,
        amount: int,
        amount_received: int,
        currency: str,
        status: str,
        stripe_customer_id: Optional[str] = None,
    ) -> Payment:
        """Insert a payment or update it if it already exists."""

        if (
            not isinstance(stripe_payment_intent_id, str)
            or not stripe_payment_intent_id.strip()
        ):
            raise ValueError("Stripe PaymentIntent ID cannot be empty")

        if (
            not isinstance(amount, int)
            or isinstance(amount, bool)
            or amount <= 0
        ):
            raise ValueError("Amount must be a positive integer")

        if (
            not isinstance(amount_received, int)
            or isinstance(amount_received, bool)
            or amount_received < 0
        ):
            raise ValueError(
                "Amount received must be a non-negative integer"
            )

        if not isinstance(currency, str) or len(currency.strip()) != 3:
            raise ValueError("Currency must be a three-letter code")

        if not isinstance(status, str) or not status.strip():
            raise ValueError("Payment status cannot be empty")

        if stripe_customer_id is not None:
            if (
                not isinstance(stripe_customer_id, str)
                or not stripe_customer_id.strip()
            ):
                raise ValueError("Stripe customer ID cannot be empty")

        now = datetime.now(timezone.utc)

        normalized_customer_id = (
            stripe_customer_id.strip()
            if stripe_customer_id is not None
            else None
        )

        insert_statement = insert(Payment).values(
            stripe_payment_intent_id=stripe_payment_intent_id.strip(),
            stripe_customer_id=normalized_customer_id,
            amount=amount,
            amount_received=amount_received,
            currency=currency.strip().lower(),
            status=status.strip(),
            created_at=now,
            updated_at=now,
        )

        statement = (
            insert_statement
            .on_conflict_do_update(
                index_elements=[Payment.stripe_payment_intent_id],
                set_={
                    "stripe_customer_id": func.coalesce(
                        insert_statement.excluded.stripe_customer_id,
                        Payment.stripe_customer_id,
                    ),
                    "amount": amount,
                    "amount_received": amount_received,
                    "currency": currency.strip().lower(),
                    "status": status.strip(),
                    "updated_at": now,
                },
            )
            .returning(Payment)
        )

        with self.session_factory.begin() as session:
            payment = session.execute(statement).scalar_one()

        return payment

    def get_payment(
        self,
        stripe_payment_intent_id: str,
    ) -> Optional[Payment]:
        """Retrieve a payment using its Stripe PaymentIntent ID."""

        if (
            not isinstance(stripe_payment_intent_id, str)
            or not stripe_payment_intent_id.strip()
        ):
            raise ValueError("Stripe PaymentIntent ID cannot be empty")

        statement = select(Payment).where(
            Payment.stripe_payment_intent_id
            == stripe_payment_intent_id.strip()
        )

        with self.session_factory() as session:
            return session.execute(statement).scalar_one_or_none()

    def get_payment_by_id(self, payment_id: int) -> Optional[Payment]:
        """Retrieve a payment using its local database ID."""

        if (
            not isinstance(payment_id, int)
            or isinstance(payment_id, bool)
            or payment_id <= 0
        ):
            raise ValueError("Payment ID must be a positive integer")

        statement = select(Payment).where(Payment.id == payment_id)

        with self.session_factory() as session:
            return session.execute(statement).scalar_one_or_none()
