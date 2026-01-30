"""
Event handler endpoints for Dapr pub/sub subscriptions (Phase 5 - US7).

This module handles incoming CloudEvents from Kafka via Dapr sidecar.
Events are received when other services publish task lifecycle events.

Endpoints:
- POST /api/events/task: Handle task event subscriptions from Dapr
- GET /api/events/subscriptions: Dapr subscription discovery endpoint
"""

import logging
from typing import Any

from fastapi import APIRouter, Request, status
from fastapi.responses import JSONResponse
from pydantic import BaseModel

logger = logging.getLogger(__name__)

router = APIRouter()


# =============================================================================
# Schemas
# =============================================================================


class CloudEventRequest(BaseModel):
    """CloudEvent envelope from Dapr."""

    id: str
    source: str
    type: str
    specversion: str = "1.0"
    datacontenttype: str = "application/json"
    data: dict[str, Any]
    subject: str | None = None
    time: str | None = None


class DaprSubscription(BaseModel):
    """Dapr subscription declaration."""

    pubsubname: str
    topic: str
    route: str


# =============================================================================
# Dapr Subscription Discovery
# =============================================================================


@router.get(
    "/subscriptions",
    response_model=list[DaprSubscription],
    summary="Dapr subscription discovery",
    description="Returns list of pub/sub subscriptions for Dapr sidecar discovery.",
)
async def get_subscriptions() -> list[DaprSubscription]:
    """
    Dapr calls this endpoint to discover what topics to subscribe to.

    This is an alternative to declarative subscription YAML.
    Dapr sidecar will call GET /dapr/subscribe on startup.
    """
    return [
        DaprSubscription(
            pubsubname="todo-pubsub",
            topic="task-events",
            route="/api/events/task",
        )
    ]


# =============================================================================
# Event Handlers
# =============================================================================


@router.post(
    "/task",
    status_code=status.HTTP_200_OK,
    summary="Handle task event",
    description="Receives task lifecycle events from Dapr pub/sub (Kafka).",
)
async def handle_task_event(request: Request) -> JSONResponse:
    """
    Handle incoming task events from Dapr pub/sub.

    This endpoint receives CloudEvents when tasks are created, updated,
    completed, or deleted. Currently logs events for observability.

    Future use cases:
    - Trigger webhooks to external systems
    - Update analytics/reporting databases
    - Send notifications to connected clients
    - Sync with external task management systems

    Returns:
        JSONResponse with status "SUCCESS" to acknowledge receipt.
        Dapr will retry if non-2xx response is returned.
    """
    try:
        # Parse CloudEvent from request body
        body = await request.json()

        # Extract event metadata
        event_id = body.get("id", "unknown")
        event_type = body.get("type", "unknown")
        event_source = body.get("source", "unknown")
        event_data = body.get("data", {})
        event_subject = body.get("subject")

        # Log event receipt for observability
        logger.info(
            "Received task event",
            extra={
                "event_id": event_id,
                "event_type": event_type,
                "event_source": event_source,
                "task_id": event_subject or event_data.get("task_id"),
            },
        )

        # Process based on event type
        if event_type == "todo.task.created":
            logger.info(
                "Task created event processed",
                extra={"task_title": event_data.get("title")},
            )

        elif event_type == "todo.task.updated":
            logger.info(
                "Task updated event processed",
                extra={"task_id": event_subject},
            )

        elif event_type == "todo.task.completed":
            logger.info(
                "Task completed event processed",
                extra={
                    "task_id": event_subject,
                    "next_task_id": event_data.get("next_task_id"),
                },
            )

        elif event_type == "todo.task.deleted":
            logger.info(
                "Task deleted event processed",
                extra={
                    "task_id": event_subject,
                    "delete_series": event_data.get("delete_series"),
                },
            )

        else:
            logger.warning(
                "Unknown event type received",
                extra={"event_type": event_type},
            )

        # Return SUCCESS to acknowledge receipt
        # Dapr expects {"status": "SUCCESS"} or HTTP 200/204
        return JSONResponse(
            status_code=status.HTTP_200_OK,
            content={"status": "SUCCESS"},
        )

    except Exception as e:
        logger.error(
            "Failed to process task event",
            extra={"error": str(e)},
            exc_info=True,
        )
        # Return error - Dapr will retry based on configuration
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content={"status": "RETRY", "message": str(e)},
        )


# =============================================================================
# Health Check for Event Subsystem
# =============================================================================


@router.get(
    "/health",
    summary="Event subsystem health",
    description="Check if event handler is ready to receive events.",
)
async def event_health() -> dict[str, str]:
    """
    Health check for the event handling subsystem.

    Returns:
        Health status of the event handler.
    """
    return {
        "status": "healthy",
        "subsystem": "events",
        "pubsub": "todo-pubsub",
        "topic": "task-events",
    }
