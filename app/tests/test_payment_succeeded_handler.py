from unittest.mock import Mock

import pytest

from app.src.stripe_services.webhooks.handlers import PaymentSucceededHandler


@pytest.fixture
def payment_repository():
    return Mock()


@pytest.fixture
def handler(payment_repository):
    return PaymentSucceededHandler(payment_repository)


@pytest.fixture
def successful_event():
    return {
        "id": "evt_test_123",
        "type": "payment_intent.succeeded",
        "data": {
            "object": {
                "id": "pi_test_123",
                "amount": 2000,
                "amount_received": 2000,
                "currency": "usd",
                "status": "succeeded",
                "customer": "cus_test_123",
            }
        },
    }


def test_process_successful_payment(
    handler,
    payment_repository,
    successful_event,
):
    handler(successful_event)

    payment_repository.save_payment.assert_called_once_with(
        stripe_payment_intent_id="pi_test_123",
        stripe_customer_id="cus_test_123",
        amount=2000,
        amount_received=2000,
        currency="usd",
        status="succeeded",
    )


def test_process_payment_without_customer(
    handler,
    payment_repository,
    successful_event,
):
    successful_event["data"]["object"]["customer"] = None

    handler(successful_event)

    assert payment_repository.save_payment.call_args.kwargs[
        "stripe_customer_id"
    ] is None


def test_process_payment_with_customer_object(
    handler,
    payment_repository,
    successful_event,
):
    successful_event["data"]["object"]["customer"] = {
        "id": "cus_test_456"
    }

    handler(successful_event)

    assert payment_repository.save_payment.call_args.kwargs[
        "stripe_customer_id"
    ] == "cus_test_456"


def test_reject_event_without_data(handler):
    with pytest.raises(ValueError, match="Stripe event data is missing"):
        handler({"id": "evt_test_123"})


def test_reject_event_without_payment_object(handler):
    with pytest.raises(ValueError, match="PaymentIntent object is missing"):
        handler({"data": {}})
