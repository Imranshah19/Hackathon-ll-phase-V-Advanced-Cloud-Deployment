# Spec-Driven Deployment Blueprint

**Project**: AI-Powered Todo Chatbot
**Methodology**: Spec-Driven Development (SDD)
**Version**: 1.0.0
**Last Updated**: 2026-01-30

---

## Executive Summary

This blueprint documents the Spec-Driven Development methodology used to evolve the Todo App from Phase 1 (Console) through Phase 5 (Advanced Cloud Deployment). SDD ensures traceability, consistency, and AI-assisted development while maintaining architectural integrity.

---

## 1. SDD Workflow Overview

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                        SPEC-DRIVEN DEVELOPMENT FLOW                          │
└─────────────────────────────────────────────────────────────────────────────┘

  ┌──────────────┐    ┌──────────────┐    ┌──────────────┐    ┌──────────────┐
  │ CONSTITUTION │───▶│    SPECIFY   │───▶│     PLAN     │───▶│    TASKS     │
  │   (Govern)   │    │    (What)    │    │    (How)     │    │   (Steps)    │
  └──────────────┘    └──────────────┘    └──────────────┘    └──────────────┘
         │                   │                   │                   │
         ▼                   ▼                   ▼                   ▼
  ┌──────────────┐    ┌──────────────┐    ┌──────────────┐    ┌──────────────┐
  │  Principles  │    │  User Stories│    │  Architecture│    │  Checklist   │
  │  Constraints │    │  Requirements│    │  Decisions   │    │  TDD Ready   │
  │  Tech Stack  │    │  Edge Cases  │    │  Data Model  │    │  Parallel    │
  └──────────────┘    └──────────────┘    └──────────────┘    └──────────────┘
                                                                     │
                              ┌───────────────────────────────────────┘
                              ▼
                     ┌──────────────┐
                     │  IMPLEMENT   │
                     │  (TDD Cycle) │
                     └──────────────┘
                              │
              ┌───────────────┼───────────────┐
              ▼               ▼               ▼
       ┌──────────┐    ┌──────────┐    ┌──────────┐
       │   RED    │───▶│  GREEN   │───▶│ REFACTOR │
       │  (Test)  │    │  (Code)  │    │ (Polish) │
       └──────────┘    └──────────┘    └──────────┘
```

---

## 2. Artifact Hierarchy

### Directory Structure

```
project-root/
├── .specify/
│   ├── memory/
│   │   └── constitution.md          # Project governance
│   ├── templates/
│   │   ├── spec-template.md
│   │   ├── plan-template.md
│   │   ├── tasks-template.md
│   │   └── phr-template.prompt.md
│   └── scripts/
│       └── bash/
│           └── create-phr.sh
│
├── specs/
│   └── <feature-branch>/
│       ├── spec.md                  # What to build
│       ├── plan.md                  # How to build
│       ├── tasks.md                 # Step-by-step
│       ├── data-model.md            # Entity definitions
│       ├── research.md              # Technical research
│       ├── quickstart.md            # Validation guide
│       └── contracts/
│           └── <api>.yaml           # OpenAPI specs
│
├── history/
│   ├── prompts/
│   │   ├── constitution/            # Constitution changes
│   │   ├── <feature-name>/          # Feature PHRs
│   │   └── general/                 # General PHRs
│   └── adr/
│       └── <NNN>-<decision>.md      # Architecture decisions
│
└── docs/
    ├── blueprints/                  # High-level architecture
    └── deployment-*.md              # Deployment guides
```

### Artifact Relationships

```
Constitution (v4.0.0)
    │
    ├── Principles (10 core principles)
    │       │
    │       ▼
    ├── Spec.md ◄─── User Stories (8)
    │       │              │
    │       │              ▼
    │       │        Requirements (FR-001 to FR-035)
    │       │              │
    │       ▼              ▼
    ├── Plan.md ◄─── Architecture Decisions
    │       │              │
    │       │              ▼
    │       │        Data Model + Contracts
    │       │              │
    │       ▼              ▼
    └── Tasks.md ◄─── Implementation Steps (110)
            │
            ▼
        PHR Records ───▶ ADR Suggestions
```

---

## 3. Phase Evolution Model

### Phase Progression

| Phase | Focus | Deliverables | Constitution Version |
|-------|-------|--------------|---------------------|
| 1 | Console App | CLI, In-memory | v1.0.0 |
| 2 | Full-Stack Web | FastAPI, Next.js, PostgreSQL | v2.0.0 |
| 3 | AI Chatbot | NLP, OpenAI, Conversations | v2.1.0 |
| 4 | Local K8s | Minikube, Helm, Docker | v3.0.0 |
| 5 | Advanced Cloud | Kafka, Dapr, DOKS, Urdu | v4.0.0 |

### Phase 5 Feature Breakdown

```
Phase 5: Advanced Features
├── P1 (Must Have)
│   ├── US1: Task Priority Management
│   ├── US2: Tags & Categorization
│   └── US3: Filtering & Sorting
│
├── P2 (Should Have)
│   ├── US4: Recurring Tasks
│   ├── US5: Task Reminders
│   └── US6: Bilingual Chatbot (Urdu)
│
└── P3 (Nice to Have)
    ├── US7: Event-Driven Architecture
    └── US8: Production Cloud Deployment
```

---

## 4. Spec-to-Deployment Pipeline

### Stage 1: Constitution (Governance)

```yaml
Input: Project vision, constraints
Output: constitution.md (v4.0.0)

Contents:
  - 10 Core Principles
  - Phase Evolution Model
  - Technology Stack
  - Project Structure
  - Development Workflow
  - Quality Gates
```

**Key Principles**:
1. Spec-First Development
2. Layered Architecture
3. Test-First Development (TDD)
4. Secure by Design
5. API-First Integration
6. Minimal Viable Diff
7. AI as Interpreter, Not Executor
8. Backward Compatibility
9. Intent Preservation
10. Graceful AI Degradation

### Stage 2: Specify (What to Build)

```yaml
Command: /sp.specify
Input: Natural language feature description
Output: specs/<feature>/spec.md

Contents:
  - Overview
  - User Stories (with acceptance criteria)
  - Edge Cases
  - Requirements (FR-xxx)
  - Key Entities
  - Success Criteria
  - Assumptions
  - Out of Scope
```

**Example User Story Format**:
```markdown
### User Story N - Feature Name (Priority: P1/P2/P3)

As a [user type], I want to [action] so that [benefit].

**Why this priority**: [Justification]

**Independent Test**: [How to verify]

**Acceptance Scenarios**:
1. **Given** [context], **When** [action], **Then** [result].
2. **Given** [context], **When** [action], **Then** [result].
```

### Stage 3: Plan (How to Build)

```yaml
Command: /sp.plan
Input: spec.md + research.md
Output: specs/<feature>/plan.md

Contents:
  - Architecture Overview
  - Component Design
  - Data Model
  - API Contracts
  - Integration Points
  - Security Considerations
  - Performance Targets
  - Deployment Strategy
```

**Architecture Decision Trigger**:
```
If decision meets ALL criteria:
  - Long-term impact (framework, data model, API)
  - Multiple viable alternatives considered
  - Cross-cutting system influence
Then:
  Suggest ADR: "📋 Architectural decision detected: [brief]"
```

### Stage 4: Tasks (Step-by-Step)

```yaml
Command: /sp.tasks
Input: plan.md + data-model.md + contracts/
Output: specs/<feature>/tasks.md

Contents:
  - Phased task groups
  - Dependencies (blocking/parallel)
  - TDD test tasks BEFORE implementation
  - Checkpoints for validation
```

**Task Format**:
```markdown
- [ ] T001 [P] [US1] Description in backend/src/path/file.py
      │    │   │
      │    │   └── User Story reference
      │    └── [P] = Can run in parallel
      └── Task ID for tracking
```

### Stage 5: Implement (TDD Cycle)

```yaml
Command: /sp.implement
Input: tasks.md
Output: Working code + tests + PHRs

Cycle:
  RED    → Write failing test
  GREEN  → Implement minimal code
  REFACTOR → Clean up without breaking tests
```

**Implementation Order**:
```
1. Phase 1: Setup (dependencies, directories)
2. Phase 2: Foundational (models, schemas)
3. Phase 3-N: User Stories (tests → code)
4. Final Phase: Polish (docs, error handling)
```

---

## 5. Deployment Architecture

### Cloud-Native Stack

```
┌─────────────────────────────────────────────────────────────┐
│                    DIGITALOCEAN KUBERNETES                   │
├─────────────────────────────────────────────────────────────┤
│                                                              │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐      │
│  │   Ingress    │  │   Frontend   │  │   Backend    │      │
│  │   (NGINX)    │  │  (Next.js)   │  │  (FastAPI)   │      │
│  │   + TLS      │  │  Replicas: 2 │  │  Replicas: 3 │      │
│  └──────────────┘  └──────────────┘  └──────┬───────┘      │
│                                              │               │
│                         ┌────────────────────┼───────┐      │
│                         │                    │       │      │
│                         ▼                    ▼       ▼      │
│                  ┌────────────┐      ┌───────────────────┐  │
│                  │   Dapr     │      │  Dapr Components  │  │
│                  │  Sidecar   │      ├───────────────────┤  │
│                  └─────┬──────┘      │ • pubsub-kafka    │  │
│                        │             │ • state-postgres  │  │
│                        │             │ • secretstore-k8s │  │
│                        │             └───────────────────┘  │
└────────────────────────┼────────────────────────────────────┘
                         │
         ┌───────────────┼───────────────┐
         ▼               ▼               ▼
  ┌────────────┐  ┌────────────┐  ┌────────────┐
  │   Kafka    │  │    Neon    │  │  OpenAI    │
  │  (Events)  │  │ PostgreSQL │  │   (NLP)    │
  └────────────┘  └────────────┘  └────────────┘
```

### Helm Deployment

```bash
# Development (Minikube)
helm install todo-app ./helm/todo-app \
  --values helm/todo-app/values.yaml

# Production (DOKS)
helm install todo-app ./helm/todo-app \
  --values helm/todo-app/values-production.yaml \
  --set secrets.neonDbUrl=$NEON_DB_URL \
  --set secrets.openaiApiKey=$OPENAI_API_KEY \
  --set secrets.authSecret=$AUTH_SECRET
```

### Dapr Components

```bash
# Apply all Dapr components
kubectl apply -f dapr-components/pubsub-kafka.yaml
kubectl apply -f dapr-components/state-postgres.yaml
kubectl apply -f dapr-components/secretstore-k8s.yaml
```

---

## 6. Event-Driven Architecture

### Event Flow

```
Task API → TaskEventService → EventPublisher → Dapr Sidecar → Kafka
    │              │                                              │
    │              ▼                                              ▼
    │       task_events table                            task-events topic
    │       (audit trail)                                        │
    │                                                            ▼
    │                                              Subscription Handler
    │                                              /api/events/task
    ▼
Response to Client (eventual consistency)
```

### CloudEvents Schema

```json
{
  "specversion": "1.0",
  "type": "todo.task.created|updated|completed|deleted",
  "source": "/todo-app/backend",
  "id": "uuid-v4",
  "time": "ISO-8601",
  "datacontenttype": "application/json",
  "subject": "task-uuid",
  "data": {
    "task_id": "uuid",
    "user_id": "uuid",
    "title": "string",
    "is_completed": "boolean",
    "priority": "1-5",
    "tags": ["string"],
    "timestamp": "ISO-8601"
  }
}
```

### Retention & Cleanup

| Aspect | Configuration |
|--------|---------------|
| Kafka Retention | 7 days |
| DB Cleanup Job | Hourly |
| DLQ Topic | `task-events-dlq` |
| Retry | 3 attempts, 100ms backoff |

---

## 7. Bilingual Support (English/Urdu)

### Language Detection Flow

```
User Input
    │
    ▼
detect_language()
    │
    ├── Urdu (>70% Arabic script) ──▶ match_urdu_command()
    │                                        │
    │                                        ▼
    │                              CommandAction + confidence
    │
    ├── English (>70% Latin) ──────▶ AIInterpreter (OpenAI)
    │                                        │
    │                                        ▼
    │                              InterpretedCommand
    │
    └── Mixed ─────────────────────▶ Dominant language path
```

### Urdu Command Mapping

| Action | Urdu Keywords | Example |
|--------|--------------|---------|
| ADD | نیا کام، شامل کرو، بناؤ | نیا کام شامل کرو: دودھ خریدنا |
| LIST | دکھاؤ، میرے کام، فہرست | میرے کام دکھاؤ |
| COMPLETE | مکمل، ہو گیا، ختم | کام مکمل کرو |
| DELETE | حذف، مٹا دو، ہٹاؤ | کام حذف کرو |
| UPDATE | تبدیل، بدلو، ترمیم | کام میں ترمیم کرو |

---

## 8. CI/CD Pipeline

### GitHub Actions Workflow

```yaml
name: Deploy to DOKS

on:
  push:
    branches: [main]

jobs:
  build-and-deploy:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4

      # Build images
      - name: Build Backend
        run: docker build -t $REGISTRY/todo-backend:$SHA ./backend

      - name: Build Frontend
        run: docker build -t $REGISTRY/todo-frontend:$SHA ./frontend

      # Push to DOCR
      - name: Push Images
        run: |
          docker push $REGISTRY/todo-backend:$SHA
          docker push $REGISTRY/todo-frontend:$SHA

      # Deploy to DOKS
      - name: Deploy
        run: |
          helm upgrade --install todo-app ./helm/todo-app \
            --values helm/todo-app/values-production.yaml \
            --set backend.image.tag=$SHA \
            --set frontend.image.tag=$SHA
```

### Deployment Checklist

- [ ] Database migrations applied
- [ ] Secrets configured in CI/CD
- [ ] Dapr components deployed
- [ ] Kafka cluster running
- [ ] Ingress TLS configured
- [ ] Health checks passing
- [ ] Metrics endpoint accessible

---

## 9. Observability

### Metrics (Prometheus)

```
# API Metrics
http_requests_total{method, endpoint, status}
http_request_duration_seconds{method, endpoint}

# Event Metrics
events_published_total{event_type, status}

# Application Metrics
tasks_total{status, priority}
active_reminders
```

### Logging (JSON)

```json
{
  "timestamp": "2026-01-30T12:00:00.000Z",
  "level": "INFO",
  "logger": "uvicorn.access",
  "message": "POST /api/tasks 201",
  "request_id": "uuid",
  "user_id": "uuid",
  "duration_ms": 45
}
```

### Health Endpoints

| Endpoint | Purpose |
|----------|---------|
| `/health` | Liveness probe |
| `/health/ready` | Readiness probe |
| `/metrics` | Prometheus scrape |

---

## 10. Quality Gates

### Pre-Merge Checklist

- [ ] Spec.md exists and approved
- [ ] Plan.md passes Constitution Check
- [ ] Tasks.md generated from plan
- [ ] Tests written and failing (Red)
- [ ] Implementation makes tests pass (Green)
- [ ] Code refactored if needed (Refactor)
- [ ] All tests pass in CI
- [ ] PHR created for significant changes
- [ ] ADR created for architectural decisions

### Success Criteria

| Metric | Target |
|--------|--------|
| API Latency (p95) | < 500ms |
| API Availability | 99.9% |
| Event Publish Rate | 99.5% |
| Test Coverage | > 80% |
| Urdu Accuracy | > 90% |

---

## 11. Traceability Matrix

### Requirement → Implementation

| Requirement | User Story | Tasks | Tests | Files |
|-------------|------------|-------|-------|-------|
| FR-001 to FR-003 | US1 | T018-T026 | test_task_priority.py | PriorityPicker.tsx |
| FR-004 to FR-007a | US2 | T027-T038 | test_tags.py | TagManager.tsx |
| FR-008 to FR-011 | US3 | T039-T049 | test_task_filters.py | TaskFilters.tsx |
| FR-012 to FR-016 | US4 | T050-T061 | test_recurrence.py | RecurrencePicker.tsx |
| FR-017 to FR-020 | US5 | T062-T073 | test_reminders.py | ReminderPicker.tsx |
| FR-021 to FR-024 | US6 | T074-T083 | test_urdu_nlp.py | urdu.py |
| FR-025 to FR-028a | US7 | T084-T094 | test_events.py | publisher.py |
| FR-029 to FR-035 | US8 | T095-T103 | smoke-test.sh | Helm charts |

---

## 12. Commands Reference

| Command | Purpose | Output |
|---------|---------|--------|
| `/sp.specify` | Create feature spec | spec.md |
| `/sp.clarify` | Ask clarifying questions | Updated spec.md |
| `/sp.plan` | Generate architecture plan | plan.md |
| `/sp.tasks` | Generate task checklist | tasks.md |
| `/sp.implement` | Execute TDD cycle | Code + Tests |
| `/sp.phr` | Record prompt history | PHR file |
| `/sp.adr` | Document architecture decision | ADR file |
| `/sp.analyze` | Cross-artifact consistency check | Report |

---

**Document Version**: 1.0.0
**Methodology**: Spec-Driven Development (SDD)
**Project Phase**: 5 (Complete)
