
from datetime import datetime, timedelta, timezone
from typing import Optional

from sqlalchemy import and_, or_, select, update
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.orm import sessionmaker

from app.src.database.database import SessionLocal
from app.src.database.models.webhook_event import WebhookEvent


class WebhookEventRepository:
    """Handles persistent Stripe webhook event storage."""

    def __init__(
        self,
        session_factory: sessionmaker = SessionLocal,
        stale_after_seconds: int = 600,
    ):
        if (
            not isinstance(stale_after_seconds, int)
            or isinstance(stale_after_seconds, bool)
            or stale_after_seconds <= 0
        ):
            raise ValueError(
                "stale_after_seconds must be a positive integer"
            )

        self.session_factory = session_factory
        self.stale_after_seconds = stale_after_seconds

    @staticmethod
    def _validate_event_details(
        stripe_event_id: str,
        event_type: str,
    ) -> None:
        if (
            not isinstance(stripe_event_id, str)
            or not stripe_event_id.strip()
        ):
            raise ValueError("Stripe event ID cannot be empty")

        if (
            not isinstance(event_type, str)
            or not event_type.strip()
        ):
            raise ValueError("Stripe event type cannot be empty")

    def claim_event(
        self,
        stripe_event_id: str,
        event_type: str,
    ) -> bool:
        """
        Claim a new event, retry a failed event,
        or recover a stale processing event.

        Returns:
            True: Event successfully claimed.
            False: Event is already processing or processed.
        """

        self._validate_event_details(
            stripe_event_id,
            event_type,
        )

        now = datetime.now(timezone.utc)

        stale_before = now - timedelta(
            seconds=self.stale_after_seconds
        )

        statement = (
            insert(WebhookEvent)
            .values(
                stripe_event_id=stripe_event_id.strip(),
                event_type=event_type.strip(),
                status="processing",
                processing_started_at=now,
            )
            .on_conflict_do_update(
                index_elements=[WebhookEvent.stripe_event_id],
                set_={
                    "status": "processing",
                    "processing_started_at": now,
                    "error_message": None,
                    "processed_at": None,
                },
                where=or_(
                    WebhookEvent.status == "failed",
                    and_(
                        WebhookEvent.status == "processing",
                        WebhookEvent.processing_started_at.is_not(None),
                        WebhookEvent.processing_started_at < stale_before,
                    ),
                ),
            )
            .returning(WebhookEvent.id)
        )

        with self.session_factory.begin() as session:
            result = session.execute(statement)
            claimed_id = result.scalar_one_or_none()

        return claimed_id is not None

    def mark_processed(
        self,
        stripe_event_id: str,
    ) -> bool:
        """Mark an event as successfully processed."""

        statement = (
            update(WebhookEvent)
            .where(
                WebhookEvent.stripe_event_id == stripe_event_id,
                WebhookEvent.status == "processing",
            )
            .values(
                status="processed",
                processed_at=datetime.now(timezone.utc),
                processing_started_at=None,
                error_message=None,
            )
        )

        with self.session_factory.begin() as session:
            result = session.execute(statement)

        return result.rowcount == 1

    def mark_failed(
        self,
        stripe_event_id: str,
        error_message: str,
    ) -> bool:
        """Record a processing failure."""

        statement = (
            update(WebhookEvent)
            .where(
                WebhookEvent.stripe_event_id == stripe_event_id,
                WebhookEvent.status == "processing",
            )
            .values(
                status="failed",
                processing_started_at=None,
                error_message=str(error_message)[:2000],
            )
        )

        with self.session_factory.begin() as session:
            result = session.execute(statement)

        return result.rowcount == 1

    def get_event(
        self,
        stripe_event_id: str,
    ) -> Optional[WebhookEvent]:
        """Retrieve an event using its Stripe event ID."""

        statement = select(WebhookEvent).where(
            WebhookEvent.stripe_event_id == stripe_event_id
        )

        with self.session_factory() as session:
            return session.execute(
                statement
            ).scalar_one_or_none()
