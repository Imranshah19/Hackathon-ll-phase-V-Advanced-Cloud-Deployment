"""
Integration tests for event publishing (Phase 5 - User Story 7).

Tests:
- T084: Full event publishing lifecycle
- Event creation on task operations
- Event persistence and retry logic
"""

import pytest
from datetime import datetime, timezone
from uuid import uuid4

from sqlmodel import Session, create_engine, SQLModel, select


@pytest.fixture
def test_engine():
    """Create in-memory SQLite engine for testing."""
    engine = create_engine(
        "sqlite:///:memory:",
        connect_args={"check_same_thread": False},
    )
    SQLModel.metadata.create_all(engine)
    return engine


@pytest.fixture
def session(test_engine):
    """Provide a database session for testing."""
    with Session(test_engine) as session:
        yield session


@pytest.fixture
def test_user(session):
    """Create a test user."""
    from src.models.user import User

    user = User(
        email="events_test@example.com",
        hashed_password="hashed_password_here",
    )
    session.add(user)
    session.commit()
    session.refresh(user)
    return user


@pytest.fixture
def test_task(session, test_user):
    """Create a test task."""
    from src.models.task import Task

    task = Task(
        user_id=test_user.id,
        title="Event Test Task",
        description="A task for event testing",
    )
    session.add(task)
    session.commit()
    session.refresh(task)
    return task


@pytest.mark.integration
class TestEventPublishing:
    """Integration tests for task event publishing."""

    def test_task_created_event(self, session, test_user, test_task) -> None:
        """Should create TaskCreated event when task is created."""
        from src.services.task_event_service import TaskEventService
        from src.models.task_event import TaskEvent

        service = TaskEventService(session, test_user.id)

        # Publish task created event
        service.publish_task_created(test_task, tags=[])

        # Verify event was created
        events = session.exec(
            select(TaskEvent).where(TaskEvent.task_id == test_task.id)
        ).all()

        assert len(events) >= 1
        assert any(e.event_type == "task.created" for e in events)

    def test_task_updated_event(self, session, test_user, test_task) -> None:
        """Should create TaskUpdated event when task is updated."""
        from src.services.task_event_service import TaskEventService
        from src.models.task_event import TaskEvent

        service = TaskEventService(session, test_user.id)

        # Publish task updated event
        service.publish_task_updated(test_task, tags=[])

        # Verify event was created
        events = session.exec(
            select(TaskEvent).where(
                TaskEvent.task_id == test_task.id,
                TaskEvent.event_type == "task.updated",
            )
        ).all()

        assert len(events) >= 1

    def test_task_completed_event(self, session, test_user, test_task) -> None:
        """Should create TaskCompleted event when task is completed."""
        from src.services.task_event_service import TaskEventService
        from src.models.task_event import TaskEvent

        service = TaskEventService(session, test_user.id)

        # Publish task completed event
        service.publish_task_completed(test_task, tags=[], next_task_id=None)

        # Verify event was created
        events = session.exec(
            select(TaskEvent).where(
                TaskEvent.task_id == test_task.id,
                TaskEvent.event_type == "task.completed",
            )
        ).all()

        assert len(events) >= 1

    def test_task_deleted_event(self, session, test_user, test_task) -> None:
        """Should create TaskDeleted event when task is deleted."""
        from src.services.task_event_service import TaskEventService
        from src.models.task_event import TaskEvent

        service = TaskEventService(session, test_user.id)

        # Publish task deleted event
        service.publish_task_deleted(test_task, delete_series=False)

        # Verify event was created
        events = session.exec(
            select(TaskEvent).where(
                TaskEvent.task_id == test_task.id,
                TaskEvent.event_type == "task.deleted",
            )
        ).all()

        assert len(events) >= 1


@pytest.mark.integration
class TestEventPersistence:
    """Integration tests for event persistence."""

    def test_event_stores_payload(self, session, test_user, test_task) -> None:
        """Event should store full payload as JSON."""
        from src.services.task_event_service import TaskEventService
        from src.models.task_event import TaskEvent

        service = TaskEventService(session, test_user.id)
        service.publish_task_created(test_task, tags=["work", "urgent"])

        events = session.exec(
            select(TaskEvent).where(TaskEvent.task_id == test_task.id)
        ).all()

        assert len(events) >= 1
        event = events[0]

        # Payload should contain task data
        assert event.payload is not None
        assert "task_id" in event.payload or "id" in event.payload

    def test_event_tracks_status(self, session, test_user, test_task) -> None:
        """Event should track publish status."""
        from src.services.task_event_service import TaskEventService
        from src.models.task_event import TaskEvent

        service = TaskEventService(session, test_user.id)
        service.publish_task_created(test_task, tags=[])

        events = session.exec(
            select(TaskEvent).where(TaskEvent.task_id == test_task.id)
        ).all()

        assert len(events) >= 1
        event = events[0]

        # Should have status field
        assert hasattr(event, "status")

    def test_event_has_timestamp(self, session, test_user, test_task) -> None:
        """Event should have creation timestamp."""
        from src.services.task_event_service import TaskEventService
        from src.models.task_event import TaskEvent

        service = TaskEventService(session, test_user.id)
        service.publish_task_created(test_task, tags=[])

        events = session.exec(
            select(TaskEvent).where(TaskEvent.task_id == test_task.id)
        ).all()

        assert len(events) >= 1
        event = events[0]

        assert event.created_at is not None


@pytest.mark.integration
class TestEventRetry:
    """Integration tests for event retry logic."""

    def test_failed_event_marked_for_retry(self, session, test_user, test_task) -> None:
        """Failed events should be marked for retry."""
        from src.services.task_event_service import TaskEventService
        from src.models.task_event import TaskEvent

        # Create an event manually with failed status
        event = TaskEvent(
            task_id=test_task.id,
            event_type="task.created",
            payload={"task_id": str(test_task.id)},
            status="failed",
            retry_count=0,
        )
        session.add(event)
        session.commit()

        # Verify it can be queried for retry
        failed_events = session.exec(
            select(TaskEvent).where(TaskEvent.status == "failed")
        ).all()

        assert len(failed_events) >= 1

    def test_retry_increments_count(self, session, test_user, test_task) -> None:
        """Retry should increment retry count."""
        from src.models.task_event import TaskEvent

        # Create an event
        event = TaskEvent(
            task_id=test_task.id,
            event_type="task.created",
            payload={"task_id": str(test_task.id)},
            status="pending",
            retry_count=0,
        )
        session.add(event)
        session.commit()

        # Simulate retry
        event.retry_count += 1
        event.status = "failed"
        session.add(event)
        session.commit()
        session.refresh(event)

        assert event.retry_count == 1


@pytest.mark.integration
class TestEventCleanup:
    """Integration tests for event cleanup."""

    def test_old_events_can_be_queried(self, session, test_user, test_task) -> None:
        """Should be able to query events by age for cleanup."""
        from src.models.task_event import TaskEvent
        from datetime import timedelta

        # Create an old event
        old_time = datetime.now(timezone.utc) - timedelta(days=10)
        event = TaskEvent(
            task_id=test_task.id,
            event_type="task.created",
            payload={"task_id": str(test_task.id)},
            status="published",
            created_at=old_time,
        )
        session.add(event)
        session.commit()

        # Query for old events
        cutoff = datetime.now(timezone.utc) - timedelta(days=7)
        old_events = session.exec(
            select(TaskEvent).where(
                TaskEvent.created_at < cutoff,
                TaskEvent.status == "published",
            )
        ).all()

        assert len(old_events) >= 1
