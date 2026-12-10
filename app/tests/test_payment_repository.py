
from uuid import uuid4

import pytest
from sqlalchemy import delete

from app.src.database.database import SessionLocal
from app.src.database.models.payment import Payment
from app.src.database.repositories.payment_repository import PaymentRepository


@pytest.fixture
def repository():
    return PaymentRepository()


@pytest.fixture
def payment_intent_id():
    return f"pi_test_{uuid4().hex}"


@pytest.fixture
def cleanup_payment(payment_intent_id):
    yield payment_intent_id

    with SessionLocal.begin() as session:
        session.execute(
            delete(Payment).where(
                Payment.stripe_payment_intent_id == payment_intent_id
            )
        )


def test_save_payment(repository, cleanup_payment):
    payment = repository.save_payment(
        stripe_payment_intent_id=cleanup_payment,
        stripe_customer_id="cus_test_123",
        amount=2000,
        amount_received=2000,
        currency="USD",
        status="succeeded",
    )

    assert payment.stripe_payment_intent_id == cleanup_payment
    assert payment.stripe_customer_id == "cus_test_123"
    assert payment.amount == 2000
    assert payment.amount_received == 2000
    assert payment.currency == "usd"
    assert payment.status == "succeeded"


def test_update_existing_payment_without_duplicate(repository, cleanup_payment):
    first = repository.save_payment(
        stripe_payment_intent_id=cleanup_payment,
        amount=2000,
        amount_received=0,
        currency="usd",
        status="processing",
    )

    second = repository.save_payment(
        stripe_payment_intent_id=cleanup_payment,
        amount=2000,
        amount_received=2000,
        currency="USD",
        status="succeeded",
    )

    assert first.id == second.id
    assert second.amount_received == 2000
    assert second.status == "succeeded"


def test_preserve_customer_id_when_update_has_no_customer_id(
    repository,
    cleanup_payment,
):
    first = repository.save_payment(
        stripe_payment_intent_id=cleanup_payment,
        stripe_customer_id="cus_original_123",
        amount=2000,
        amount_received=0,
        currency="usd",
        status="processing",
    )

    second = repository.save_payment(
        stripe_payment_intent_id=cleanup_payment,
        stripe_customer_id=None,
        amount=2000,
        amount_received=2000,
        currency="usd",
        status="succeeded",
    )

    assert first.id == second.id
    assert second.stripe_customer_id == "cus_original_123"
    assert second.status == "succeeded"
    assert second.amount_received == 2000


def test_update_customer_id_when_new_customer_id_is_provided(
    repository,
    cleanup_payment,
):
    repository.save_payment(
        stripe_payment_intent_id=cleanup_payment,
        stripe_customer_id="cus_original_123",
        amount=2000,
        amount_received=0,
        currency="usd",
        status="processing",
    )

    updated = repository.save_payment(
        stripe_payment_intent_id=cleanup_payment,
        stripe_customer_id="cus_updated_456",
        amount=2000,
        amount_received=2000,
        currency="usd",
        status="succeeded",
    )

    assert updated.stripe_customer_id == "cus_updated_456"


def test_get_payment(repository, cleanup_payment):
    repository.save_payment(
        stripe_payment_intent_id=cleanup_payment,
        amount=1500,
        amount_received=1500,
        currency="usd",
        status="succeeded",
    )

    payment = repository.get_payment(cleanup_payment)

    assert payment is not None
    assert payment.stripe_payment_intent_id == cleanup_payment


def test_get_payment_by_id(repository, cleanup_payment):
    saved = repository.save_payment(
        stripe_payment_intent_id=cleanup_payment,
        amount=1500,
        amount_received=1500,
        currency="usd",
        status="succeeded",
    )

    payment = repository.get_payment_by_id(saved.id)

    assert payment is not None
    assert payment.id == saved.id


def test_get_nonexistent_payment(repository):
    payment = repository.get_payment(f"pi_missing_{uuid4().hex}")

    assert payment is None


def test_reject_empty_payment_intent_id(repository):
    with pytest.raises(ValueError, match="PaymentIntent ID cannot be empty"):
        repository.save_payment(
            stripe_payment_intent_id=" ",
            amount=1000,
            amount_received=0,
            currency="usd",
            status="processing",
        )


def test_reject_invalid_amount(repository):
    with pytest.raises(ValueError, match="Amount must be a positive integer"):
        repository.save_payment(
            stripe_payment_intent_id="pi_test_invalid",
            amount=-100,
            amount_received=0,
            currency="usd",
            status="processing",
        )
