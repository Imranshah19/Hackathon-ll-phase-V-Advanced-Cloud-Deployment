"""
Unit tests for event schema validation (Phase 5 - User Story 7).

Tests:
- T085: Event schema validation for CloudEvents format
- Schema compliance with CloudEvents specification v1.0
- TaskEventData structure validation
"""

import pytest
from datetime import datetime
from uuid import uuid4


@pytest.mark.unit
class TestCloudEventSchema:
    """Unit tests for CloudEvent schema compliance."""

    def test_cloudevent_required_fields(self) -> None:
        """CloudEvent should have all required fields per spec."""
        from src.events.schemas import CloudEvent

        event = CloudEvent(
            type="todo.task.created",
        )

        # Required fields per CloudEvents spec v1.0
        assert event.specversion == "1.0"
        assert event.type == "todo.task.created"
        assert event.source == "/todo-app/backend"
        assert event.id is not None
        assert len(event.id) > 0

    def test_cloudevent_default_values(self) -> None:
        """CloudEvent should have correct default values."""
        from src.events.schemas import CloudEvent

        event = CloudEvent(type="todo.task.created")

        assert event.specversion == "1.0"
        assert event.source == "/todo-app/backend"
        assert event.datacontenttype == "application/json"
        assert event.data == {}

    def test_cloudevent_with_data(self) -> None:
        """CloudEvent should accept custom data payload."""
        from src.events.schemas import CloudEvent

        data = {
            "task_id": str(uuid4()),
            "title": "Test Task",
            "is_completed": False,
        }

        event = CloudEvent(
            type="todo.task.created",
            data=data,
        )

        assert event.data == data
        assert event.data["title"] == "Test Task"

    def test_cloudevent_with_subject(self) -> None:
        """CloudEvent should accept optional subject field."""
        from src.events.schemas import CloudEvent

        task_id = str(uuid4())
        event = CloudEvent(
            type="todo.task.created",
            subject=task_id,
        )

        assert event.subject == task_id

    def test_cloudevent_unique_ids(self) -> None:
        """Each CloudEvent should have a unique ID."""
        from src.events.schemas import CloudEvent

        event1 = CloudEvent(type="todo.task.created")
        event2 = CloudEvent(type="todo.task.created")

        assert event1.id != event2.id

    def test_cloudevent_timestamp(self) -> None:
        """CloudEvent should have a valid timestamp."""
        from src.events.schemas import CloudEvent

        event = CloudEvent(type="todo.task.created")

        assert event.time is not None
        assert isinstance(event.time, datetime)


@pytest.mark.unit
class TestTaskEventType:
    """Unit tests for TaskEventType enum."""

    def test_event_type_values(self) -> None:
        """TaskEventType should have correct values."""
        from src.events.schemas import TaskEventType

        assert TaskEventType.CREATED == "todo.task.created"
        assert TaskEventType.UPDATED == "todo.task.updated"
        assert TaskEventType.COMPLETED == "todo.task.completed"
        assert TaskEventType.DELETED == "todo.task.deleted"

    def test_event_type_is_string(self) -> None:
        """TaskEventType values should be strings."""
        from src.events.schemas import TaskEventType

        assert isinstance(TaskEventType.CREATED.value, str)
        assert isinstance(TaskEventType.UPDATED.value, str)

    def test_all_event_types_exist(self) -> None:
        """All required event types should exist."""
        from src.events.schemas import TaskEventType

        expected_types = ["CREATED", "UPDATED", "COMPLETED", "DELETED"]
        actual_types = [t.name for t in TaskEventType]

        for expected in expected_types:
            assert expected in actual_types


@pytest.mark.unit
class TestTaskEventData:
    """Unit tests for TaskEventData schema."""

    def test_task_event_data_required_fields(self) -> None:
        """TaskEventData should require essential fields."""
        from src.events.schemas import TaskEventData

        task_id = uuid4()
        user_id = uuid4()

        data = TaskEventData(
            task_id=task_id,
            user_id=user_id,
            title="Test Task",
        )

        assert data.task_id == task_id
        assert data.user_id == user_id
        assert data.title == "Test Task"

    def test_task_event_data_defaults(self) -> None:
        """TaskEventData should have correct default values."""
        from src.events.schemas import TaskEventData

        data = TaskEventData(
            task_id=uuid4(),
            user_id=uuid4(),
            title="Test Task",
        )

        assert data.is_completed is False
        assert data.priority == 3  # Default Medium priority
        assert data.tags == []
        assert data.description is None
        assert data.due is None

    def test_task_event_data_with_tags(self) -> None:
        """TaskEventData should accept tags list."""
        from src.events.schemas import TaskEventData

        tags = ["work", "urgent", "meeting"]

        data = TaskEventData(
            task_id=uuid4(),
            user_id=uuid4(),
            title="Test Task",
            tags=tags,
        )

        assert data.tags == tags
        assert len(data.tags) == 3

    def test_task_event_data_with_priority(self) -> None:
        """TaskEventData should accept priority levels."""
        from src.events.schemas import TaskEventData

        data = TaskEventData(
            task_id=uuid4(),
            user_id=uuid4(),
            title="Critical Task",
            priority=1,  # Critical
        )

        assert data.priority == 1

    def test_task_event_data_with_due_date(self) -> None:
        """TaskEventData should accept due date."""
        from src.events.schemas import TaskEventData

        due_date = datetime(2026, 2, 15, 10, 0, 0)

        data = TaskEventData(
            task_id=uuid4(),
            user_id=uuid4(),
            title="Scheduled Task",
            due=due_date,
        )

        assert data.due == due_date

    def test_task_event_data_has_timestamp(self) -> None:
        """TaskEventData should have a timestamp."""
        from src.events.schemas import TaskEventData

        data = TaskEventData(
            task_id=uuid4(),
            user_id=uuid4(),
            title="Test Task",
        )

        assert data.timestamp is not None
        assert isinstance(data.timestamp, datetime)


@pytest.mark.unit
class TestSchemaValidation:
    """Unit tests for schema validation rules."""

    def test_cloudevent_type_validation(self) -> None:
        """CloudEvent type should match expected format."""
        from src.events.schemas import CloudEvent, TaskEventType

        for event_type in TaskEventType:
            event = CloudEvent(type=event_type.value)
            assert event.type.startswith("todo.task.")

    def test_task_event_data_serialization(self) -> None:
        """TaskEventData should serialize to dict correctly."""
        from src.events.schemas import TaskEventData

        task_id = uuid4()
        user_id = uuid4()

        data = TaskEventData(
            task_id=task_id,
            user_id=user_id,
            title="Serialization Test",
            priority=2,
            tags=["test"],
        )

        serialized = data.model_dump()

        assert serialized["task_id"] == task_id
        assert serialized["user_id"] == user_id
        assert serialized["title"] == "Serialization Test"
        assert serialized["priority"] == 2
        assert serialized["tags"] == ["test"]

    def test_cloudevent_full_payload(self) -> None:
        """CloudEvent with full TaskEventData should work correctly."""
        from src.events.schemas import CloudEvent, TaskEventData, TaskEventType

        task_id = uuid4()
        user_id = uuid4()

        task_data = TaskEventData(
            task_id=task_id,
            user_id=user_id,
            title="Full Payload Test",
            is_completed=True,
            priority=1,
            tags=["important"],
        )

        event = CloudEvent(
            type=TaskEventType.COMPLETED.value,
            subject=str(task_id),
            data=task_data.model_dump(),
        )

        assert event.type == "todo.task.completed"
        assert event.subject == str(task_id)
        assert event.data["title"] == "Full Payload Test"
        assert event.data["is_completed"] is True
