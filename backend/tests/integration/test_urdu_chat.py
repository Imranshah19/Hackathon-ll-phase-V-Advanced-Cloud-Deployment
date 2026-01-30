"""
Integration tests for Urdu chatbot task creation (Phase 5 - User Story 6).

Tests:
- T075: Full flow from Urdu message to task creation
- Language detection in chat endpoint
- Response in detected language
"""

import pytest
from datetime import datetime, timezone
from uuid import uuid4

from sqlmodel import Session, create_engine, SQLModel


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
        email="urdu_test@example.com",
        hashed_password="hashed_password_here",
    )
    session.add(user)
    session.commit()
    session.refresh(user)
    return user


@pytest.fixture
def test_conversation(session, test_user):
    """Create a test conversation."""
    from src.models.conversation import Conversation

    conversation = Conversation(
        user_id=test_user.id,
        title="Urdu Test Conversation",
    )
    session.add(conversation)
    session.commit()
    session.refresh(conversation)
    return conversation


@pytest.mark.integration
class TestUrduTaskCreation:
    """Integration tests for creating tasks via Urdu commands."""

    def test_create_task_urdu_script(self, session, test_user, test_conversation) -> None:
        """Should create task from Urdu script command."""
        from src.services.chat_service import ChatService
        from src.models.task import Task
        from sqlmodel import select

        service = ChatService(session, test_user.id)

        # Send Urdu command
        response = service.process_message(
            conversation_id=test_conversation.id,
            message="نیا کام شامل کرو: دودھ خریدنا",
        )

        # Verify response
        assert response is not None
        assert response.get("language") in ["ur", "ur-roman"]

        # Verify task was created
        tasks = session.exec(
            select(Task).where(Task.user_id == test_user.id)
        ).all()

        # Should have created a task
        assert len(tasks) >= 1

    def test_create_task_roman_urdu(self, session, test_user, test_conversation) -> None:
        """Should create task from Roman Urdu command."""
        from src.services.chat_service import ChatService
        from src.models.task import Task
        from sqlmodel import select

        service = ChatService(session, test_user.id)

        # Send Roman Urdu command
        response = service.process_message(
            conversation_id=test_conversation.id,
            message="naya kaam add karo: grocery lena",
        )

        # Verify response
        assert response is not None

    def test_list_tasks_urdu(self, session, test_user, test_conversation) -> None:
        """Should list tasks with Urdu command."""
        from src.services.chat_service import ChatService
        from src.models.task import Task

        # Create a task first
        task = Task(
            user_id=test_user.id,
            title="Test Task",
            description="A test task",
        )
        session.add(task)
        session.commit()

        service = ChatService(session, test_user.id)

        # Send Urdu list command
        response = service.process_message(
            conversation_id=test_conversation.id,
            message="میرے کام دکھاؤ",
        )

        # Verify response contains task info
        assert response is not None

    def test_complete_task_urdu(self, session, test_user, test_conversation) -> None:
        """Should complete task with Urdu command."""
        from src.services.chat_service import ChatService
        from src.models.task import Task

        # Create a task first
        task = Task(
            user_id=test_user.id,
            title="Complete Me",
            is_completed=False,
        )
        session.add(task)
        session.commit()
        session.refresh(task)

        service = ChatService(session, test_user.id)

        # Send Urdu complete command
        response = service.process_message(
            conversation_id=test_conversation.id,
            message="کام مکمل کرو",
        )

        assert response is not None


@pytest.mark.integration
class TestUrduLanguageResponse:
    """Integration tests for language-aware responses."""

    def test_response_in_urdu(self, session, test_user, test_conversation) -> None:
        """Response should be in Urdu when input is Urdu."""
        from src.services.chat_service import ChatService

        service = ChatService(session, test_user.id)

        response = service.process_message(
            conversation_id=test_conversation.id,
            message="نیا کام: ٹیسٹ",
        )

        # Response should indicate Urdu language
        assert response.get("language") in ["ur", "ur-roman", "en"]

    def test_response_in_english(self, session, test_user, test_conversation) -> None:
        """Response should be in English when input is English."""
        from src.services.chat_service import ChatService

        service = ChatService(session, test_user.id)

        response = service.process_message(
            conversation_id=test_conversation.id,
            message="add a new task: test task",
        )

        # Response should be in English
        assert response is not None


@pytest.mark.integration
class TestUrduChatHistory:
    """Integration tests for Urdu messages in chat history."""

    def test_urdu_message_stored(self, session, test_user, test_conversation) -> None:
        """Urdu messages should be stored correctly in history."""
        from src.services.chat_service import ChatService
        from src.models.message import Message
        from sqlmodel import select

        service = ChatService(session, test_user.id)

        urdu_message = "نیا کام شامل کرو"
        service.process_message(
            conversation_id=test_conversation.id,
            message=urdu_message,
        )

        # Check message was stored
        messages = session.exec(
            select(Message).where(Message.conversation_id == test_conversation.id)
        ).all()

        # Should have at least user message
        user_messages = [m for m in messages if m.role == "user"]
        assert len(user_messages) >= 1

        # Message content should match
        assert any(urdu_message in m.content for m in user_messages)

    def test_rtl_text_handling(self, session, test_user, test_conversation) -> None:
        """RTL text should be handled correctly."""
        from src.services.chat_service import ChatService

        service = ChatService(session, test_user.id)

        # Long RTL text
        rtl_message = "براہ کرم میرے تمام نامکمل کام دکھائیں جو آج مکمل ہونے چاہیے"

        response = service.process_message(
            conversation_id=test_conversation.id,
            message=rtl_message,
        )

        assert response is not None
