# AGENTS.md — Phase 5: Advanced Cloud Deployment

**Project**: AI-Powered Todo Chatbot
**Phase**: 5 — Advanced Cloud Deployment
**Mode**: Spec-Driven Development (SDD)
**Language Support**: English + Urdu

---

## Phase 5 Overview

Phase 5 extends the Todo application with advanced cloud-native features, event-driven architecture, and comprehensive task management capabilities.

### Core Objectives

| Objective | Description |
|-----------|-------------|
| Cloud Deployment | Minikube (local) + DigitalOcean Kubernetes (production) |
| Event-Driven | Kafka for messaging, Dapr for service mesh |
| Advanced Features | Recurring tasks, reminders, priorities, tags, filters, sorting |
| Multilingual | Urdu language support for chatbot interactions |
| AI Integration | OpenAI ChatKit + MCP SDK for command mapping |

---

## Feature Matrix

### Advanced Task Features

| Feature | Status | Priority | Description |
|---------|--------|----------|-------------|
| Recurring Tasks | Pending | P1 | Daily, weekly, monthly, custom recurrence patterns |
| Reminders | Pending | P1 | Time-based notifications with configurable lead times |
| Priorities | Pending | P1 | 5-level priority system (Critical, High, Medium, Low, None) |
| Tags | Pending | P2 | User-defined labels for task categorization |
| Filters | Pending | P2 | Filter by status, priority, due date, tags |
| Sorting | Pending | P2 | Sort by date, priority, title, created_at |
| CRUD Operations | Complete | P0 | Create, Read, Update, Delete tasks |

### Event-Driven Architecture

| Component | Technology | Purpose |
|-----------|------------|---------|
| Message Broker | Apache Kafka | Async event streaming |
| Service Mesh | Dapr | Sidecar pattern for service communication |
| Event Types | TaskCreated, TaskUpdated, TaskCompleted, ReminderTriggered | Domain events |
| Pub/Sub | Kafka Topics | Decoupled service communication |

### Cloud Deployment Targets

| Environment | Platform | Purpose |
|-------------|----------|---------|
| Local | Minikube | Development and testing |
| Production | DigitalOcean Kubernetes (DOKS) | Production deployment |
| CI/CD | GitHub Actions | Automated deployment pipeline |

---

## Urdu Language Support

### Chatbot Commands (Urdu)

| Urdu Command | English Equivalent | Bonsai CLI |
|--------------|-------------------|------------|
| "نیا کام شامل کرو: دودھ خریدنا" | "Add task: Buy milk" | `bonsai add --title "دودھ خریدنا"` |
| "میرے زیر التوا کام دکھاؤ" | "Show my pending tasks" | `bonsai list --status pending` |
| "کام 3 مکمل کرو" | "Complete task 3" | `bonsai complete --id 3` |
| "کام حذف کرو نمبر 5" | "Delete task 5" | `bonsai delete --id 5` |
| "آج کے کام دکھاؤ" | "Show today's tasks" | `bonsai list --due today` |
| "اہم کام دکھاؤ" | "Show important tasks" | `bonsai list --priority high` |
| "یاد دہانی لگاؤ کل صبح 9 بجے" | "Set reminder tomorrow 9 AM" | `bonsai reminder --id X --time "tomorrow 9:00"` |

### NLP Intent Detection (Bilingual)

```python
INTENT_PATTERNS = {
    "add_task": [
        r"(add|create|new|make).*task",
        r"(شامل|نیا|بناؤ).*کام",
    ],
    "list_tasks": [
        r"(show|list|display|get).*task",
        r"(دکھاؤ|فہرست).*کام",
    ],
    "complete_task": [
        r"(complete|done|finish|mark).*task",
        r"(مکمل|ختم).*کام",
    ],
    "delete_task": [
        r"(delete|remove|cancel).*task",
        r"(حذف|ہٹاؤ|مٹاؤ).*کام",
    ],
    "set_reminder": [
        r"(remind|reminder|alert).*",
        r"(یاد دہانی|یاد کراؤ).*",
    ],
}
```

---

## Agent Architecture

### Agent Types

```
┌─────────────────────────────────────────────────────────────┐
│                    ORCHESTRATOR AGENT                        │
│              (Routes to specialized agents)                  │
└──────────────────────┬──────────────────────────────────────┘
                       │
       ┌───────────────┼───────────────┐
       │               │               │
       ▼               ▼               ▼
┌─────────────┐ ┌─────────────┐ ┌─────────────┐
│ TASK AGENT  │ │ CHAT AGENT  │ │ EVENT AGENT │
│ (CRUD ops)  │ │ (NLP/Urdu)  │ │ (Kafka/Dapr)│
└─────────────┘ └─────────────┘ └─────────────┘
       │               │               │
       ▼               ▼               ▼
┌─────────────┐ ┌─────────────┐ ┌─────────────┐
│ PostgreSQL  │ │ OpenAI API  │ │ Kafka Topics│
└─────────────┘ └─────────────┘ └─────────────┘
```

### Agent Definitions

#### 1. Orchestrator Agent
- **Role**: Routes user requests to appropriate specialized agents
- **Tools**: All agent dispatch functions
- **Fallback**: CLI mode when agents unavailable

#### 2. Task Agent
- **Role**: Handles all task CRUD operations
- **Tools**: Database operations, validation
- **Events Published**: TaskCreated, TaskUpdated, TaskDeleted, TaskCompleted

#### 3. Chat Agent
- **Role**: Natural language understanding (English + Urdu)
- **Tools**: OpenAI ChatKit, MCP SDK, intent classification
- **Capabilities**: Bilingual parsing, context preservation

#### 4. Event Agent
- **Role**: Manages event-driven workflows
- **Tools**: Kafka producer/consumer, Dapr pub/sub
- **Responsibilities**: Reminder scheduling, recurring task generation

---

## OpenAI ChatKit + MCP SDK Integration

### ChatKit Configuration

```typescript
// chatkit-config.ts
export const chatKitConfig = {
  model: "gpt-4-turbo",
  temperature: 0.3,
  maxTokens: 1000,
  systemPrompt: `You are a bilingual (English/Urdu) task assistant.
    Parse user commands and map to Bonsai CLI operations.
    Preserve user intent. Ask for clarification when ambiguous.`,
  tools: [
    "add_task",
    "list_tasks",
    "update_task",
    "delete_task",
    "complete_task",
    "set_reminder",
    "create_recurring",
  ],
};
```

### MCP Server Tools

```python
# mcp_tools.py
MCP_TOOLS = {
    "todo.add": {
        "description": "Add a new task",
        "parameters": {
            "title": {"type": "string", "required": True},
            "due": {"type": "string", "format": "date-time"},
            "priority": {"type": "integer", "min": 1, "max": 5},
            "tags": {"type": "array", "items": {"type": "string"}},
            "recurrence": {"type": "string", "enum": ["daily", "weekly", "monthly", "custom"]},
        },
    },
    "todo.list": {
        "description": "List tasks with filters",
        "parameters": {
            "status": {"type": "string", "enum": ["pending", "completed", "all"]},
            "priority": {"type": "integer"},
            "tags": {"type": "array"},
            "due": {"type": "string", "enum": ["today", "week", "overdue"]},
            "sort_by": {"type": "string", "enum": ["due", "priority", "created_at", "title"]},
        },
    },
    "todo.remind": {
        "description": "Set reminder for a task",
        "parameters": {
            "task_id": {"type": "string", "required": True},
            "remind_at": {"type": "string", "format": "date-time", "required": True},
        },
    },
}
```

---

## Event-Driven Architecture

### Kafka Topics

| Topic | Publisher | Subscribers | Payload |
|-------|-----------|-------------|---------|
| `todo.tasks.created` | Task Agent | Event Agent, Notification Service | TaskCreatedEvent |
| `todo.tasks.updated` | Task Agent | Event Agent | TaskUpdatedEvent |
| `todo.tasks.completed` | Task Agent | Event Agent, Analytics | TaskCompletedEvent |
| `todo.reminders.trigger` | Scheduler | Notification Service | ReminderEvent |
| `todo.recurring.generate` | Scheduler | Task Agent | RecurringTaskEvent |

### Dapr Components

```yaml
# dapr/components/pubsub.yaml
apiVersion: dapr.io/v1alpha1
kind: Component
metadata:
  name: todo-pubsub
spec:
  type: pubsub.kafka
  version: v1
  metadata:
    - name: brokers
      value: "kafka:9092"
    - name: consumerGroup
      value: "todo-app"
    - name: authRequired
      value: "false"
```

### Event Schemas

```python
# events/schemas.py
from pydantic import BaseModel
from datetime import datetime
from typing import Optional, List

class TaskCreatedEvent(BaseModel):
    event_type: str = "TaskCreated"
    task_id: str
    user_id: str
    title: str
    priority: int
    due: Optional[datetime]
    tags: List[str] = []
    timestamp: datetime

class ReminderEvent(BaseModel):
    event_type: str = "ReminderTriggered"
    task_id: str
    user_id: str
    remind_at: datetime
    message: str
```

---

## Data Models (Extended)

### Task Model (Phase 5)

```python
class Task(SQLModel, table=True):
    id: UUID = Field(default_factory=uuid4, primary_key=True)
    user_id: UUID = Field(foreign_key="user.id")
    title: str = Field(max_length=255)
    description: Optional[str] = None
    status: TaskStatus = TaskStatus.PENDING
    priority: int = Field(default=3, ge=1, le=5)  # 1=Critical, 5=None
    due: Optional[datetime] = None

    # Phase 5 additions
    tags: List[str] = Field(default=[], sa_column=Column(ARRAY(String)))
    recurrence: Optional[str] = None  # daily, weekly, monthly, custom
    recurrence_rule: Optional[str] = None  # RRULE format
    reminder_at: Optional[datetime] = None
    parent_task_id: Optional[UUID] = None  # For recurring instances

    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
```

### Reminder Model

```python
class Reminder(SQLModel, table=True):
    id: UUID = Field(default_factory=uuid4, primary_key=True)
    task_id: UUID = Field(foreign_key="task.id")
    user_id: UUID = Field(foreign_key="user.id")
    remind_at: datetime
    sent: bool = False
    sent_at: Optional[datetime] = None
    created_at: datetime = Field(default_factory=datetime.utcnow)
```

---

## Kubernetes Deployment (Phase 5)

### Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                     DigitalOcean Kubernetes                      │
├─────────────────────────────────────────────────────────────────┤
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐             │
│  │  Frontend   │  │  Backend    │  │  Kafka      │             │
│  │  (Next.js)  │  │  (FastAPI)  │  │  Cluster    │             │
│  │  + Dapr     │  │  + Dapr     │  │             │             │
│  └──────┬──────┘  └──────┬──────┘  └──────┬──────┘             │
│         │                │                │                     │
│         └────────────────┼────────────────┘                     │
│                          │                                      │
│                    ┌─────▼─────┐                                │
│                    │  Ingress  │                                │
│                    │  (NGINX)  │                                │
│                    └─────┬─────┘                                │
└──────────────────────────┼──────────────────────────────────────┘
                           │
                    ┌──────▼──────┐
                    │ Neon Postgres│
                    │  (External)  │
                    └─────────────┘
```

### Helm Values (Phase 5)

```yaml
# helm/todo-app/values-phase5.yaml
global:
  environment: production

backend:
  replicas: 3
  image:
    repository: registry.digitalocean.com/todo-app/backend
    tag: phase5
  resources:
    requests:
      cpu: 200m
      memory: 256Mi
    limits:
      cpu: 500m
      memory: 512Mi
  dapr:
    enabled: true
    appId: todo-backend

frontend:
  replicas: 2
  image:
    repository: registry.digitalocean.com/todo-app/frontend
    tag: phase5

kafka:
  enabled: true
  replicas: 3
  persistence:
    size: 10Gi

dapr:
  enabled: true
  version: "1.12"
```

---

## Implementation Phases

### Phase 5.1: Advanced Task Features
1. Add priority field to Task model
2. Implement tags (many-to-many)
3. Add filter and sort endpoints
4. Update frontend filters component

### Phase 5.2: Recurring Tasks
1. Add recurrence fields to Task model
2. Implement RRULE parsing
3. Create recurring task scheduler
4. Generate task instances on schedule

### Phase 5.3: Reminders
1. Create Reminder model
2. Implement reminder scheduler
3. Add notification service
4. Integrate with Kafka events

### Phase 5.4: Event-Driven Architecture
1. Set up Kafka cluster
2. Configure Dapr components
3. Implement event publishers
4. Create event consumers

### Phase 5.5: Urdu Language Support
1. Add Urdu intent patterns
2. Update NLP interpreter
3. Create Urdu response templates
4. Test bilingual flows

### Phase 5.6: DigitalOcean Deployment
1. Create DOKS cluster
2. Set up container registry
3. Configure CI/CD pipeline
4. Deploy production workloads

---

## CLI Reference (Extended)

### New Bonsai Commands

| Command | Syntax | Description |
|---------|--------|-------------|
| `priority` | `bonsai priority --id <id> --level <1-5>` | Set task priority |
| `tag` | `bonsai tag --id <id> --add <tag> [--remove <tag>]` | Manage task tags |
| `remind` | `bonsai remind --id <id> --at "<datetime>"` | Set reminder |
| `recur` | `bonsai recur --id <id> --pattern <daily\|weekly\|monthly>` | Make task recurring |
| `filter` | `bonsai list --filter "priority:high,status:pending"` | Filter tasks |
| `sort` | `bonsai list --sort "due:asc,priority:desc"` | Sort tasks |

---

## Success Criteria

- [ ] All CRUD operations work with new fields (priority, tags, recurrence)
- [ ] Reminders trigger at scheduled times
- [ ] Recurring tasks generate new instances correctly
- [ ] Urdu commands parse and execute correctly
- [ ] Kafka events flow between services
- [ ] Dapr sidecars communicate properly
- [ ] DigitalOcean deployment accessible publicly
- [ ] CI/CD pipeline deploys on merge to main

---

**Version**: 5.0.0 | **Created**: 2026-01-28 | **Author**: Claude Code
