# Cloud-Native Blueprint - Phase 5

**Project**: AI-Powered Todo Chatbot
**Phase**: 5 - Advanced Features
**Date**: 2026-01-30
**Status**: Production-Ready

---

## Architecture Overview

```
                                    ┌─────────────────────────────────────────────────────────────┐
                                    │              DIGITALOCEAN KUBERNETES (DOKS)                  │
                                    │                                                              │
┌──────────────┐                    │  ┌─────────────────────────────────────────────────────┐   │
│              │                    │  │                 NGINX INGRESS                        │   │
│   Internet   │────HTTPS───────────┼─▶│              todo.example.com                       │   │
│              │                    │  │         (TLS via cert-manager)                      │   │
└──────────────┘                    │  └─────────────────────┬───────────────────────────────┘   │
                                    │                        │                                    │
                                    │           ┌────────────┴────────────┐                      │
                                    │           │                         │                      │
                                    │           ▼                         ▼                      │
                                    │  ┌─────────────────┐       ┌─────────────────┐            │
                                    │  │ Frontend Service│       │ Backend Service │            │
                                    │  │   (ClusterIP)   │       │   (ClusterIP)   │            │
                                    │  │    Port: 3000   │       │    Port: 8000   │            │
                                    │  └────────┬────────┘       └────────┬────────┘            │
                                    │           │                         │                      │
                                    │  ┌────────▼────────┐       ┌────────▼────────┐            │
                                    │  │  Frontend Pods  │       │  Backend Pods   │            │
                                    │  │    (Next.js)    │       │   (FastAPI)     │            │
                                    │  │   Replicas: 2   │       │   Replicas: 3   │            │
                                    │  │                 │       │  + Dapr Sidecar │            │
                                    │  └─────────────────┘       └────────┬────────┘            │
                                    │                                     │                      │
                                    │                         ┌───────────┴───────────┐         │
                                    │                         │                       │         │
                                    │                         ▼                       ▼         │
                                    │              ┌─────────────────┐    ┌─────────────────┐   │
                                    │              │   Dapr Sidecar  │    │   APScheduler   │   │
                                    │              │   (Port 3500)   │    │   (In-Process)  │   │
                                    │              └────────┬────────┘    └────────┬────────┘   │
                                    │                       │                      │            │
                                    └───────────────────────┼──────────────────────┼────────────┘
                                                            │                      │
                                    ┌───────────────────────┼──────────────────────┼────────────┐
                                    │       EXTERNAL        │                      │            │
                                    │                       ▼                      ▼            │
                                    │            ┌─────────────────┐    ┌─────────────────┐     │
                                    │            │  Apache Kafka   │    │ Neon PostgreSQL │     │
                                    │            │  (Managed/Self) │    │   (Serverless)  │     │
                                    │            │  topic: task-   │    │                 │     │
                                    │            │      events     │    │   - users       │     │
                                    │            └─────────────────┘    │   - tasks       │     │
                                    │                                   │   - tags        │     │
                                    │                                   │   - reminders   │     │
                                    │                                   │   - events      │     │
                                    │                                   └─────────────────┘     │
                                    └───────────────────────────────────────────────────────────┘
```

---

## Component Specifications

### Frontend (Next.js 14)

| Attribute | Value |
|-----------|-------|
| Framework | Next.js 14 (App Router) |
| Runtime | Node.js 20 Alpine |
| Port | 3000 |
| Replicas | 2 (HA) |
| Resources | 256Mi-512Mi RAM, 100m-500m CPU |
| Health Check | GET / (TCP) |
| Features | RTL support, Urdu fonts, SSE notifications |

### Backend (FastAPI)

| Attribute | Value |
|-----------|-------|
| Framework | FastAPI + Uvicorn |
| Runtime | Python 3.11 Slim |
| Port | 8000 |
| Replicas | 3 (HA) |
| Resources | 512Mi-1Gi RAM, 250m-1000m CPU |
| Health Check | GET /health |
| Dapr Sidecar | Enabled (port 3500) |
| Features | Urdu NLP, Event publishing, SSE reminders |

### Event Bus (Dapr + Kafka)

| Attribute | Value |
|-----------|-------|
| Pub/Sub Component | todo-pubsub |
| Topic | task-events |
| Event Format | CloudEvents v1.0 |
| Consumer Group | todo-app-consumer |
| Retention | 7 days |
| Max Message | 1MB |
| DLQ Topic | task-events-dlq |

### Dapr Components

```
dapr-components/
├── pubsub-kafka.yaml      # Kafka pub/sub + subscription
├── state-postgres.yaml    # PostgreSQL state store
└── secretstore-k8s.yaml   # Kubernetes secret store + RBAC
```

| Component | Type | Purpose |
|-----------|------|---------|
| todo-pubsub | pubsub.kafka | Task event streaming |
| todo-statestore | state.postgresql | Distributed state/cache |
| todo-secretstore | secretstores.kubernetes | Secret management |

### Database (Neon PostgreSQL)

| Attribute | Value |
|-----------|-------|
| Provider | Neon Serverless |
| Version | PostgreSQL 15 |
| Connection | Pooled (PgBouncer) |
| Tables | users, tasks, tags, task_tags, reminders, recurrence_rules, task_events |

---

## Event-Driven Architecture

### Event Flow

```
┌──────────────┐     ┌──────────────┐     ┌──────────────┐     ┌──────────────┐
│  Task API    │────▶│ TaskEvent    │────▶│ Dapr Sidecar │────▶│    Kafka     │
│  Endpoint    │     │ Service      │     │  Publisher   │     │  Broker      │
└──────────────┘     └──────────────┘     └──────────────┘     └──────────────┘
       │                    │
       │                    ▼
       │             ┌──────────────┐
       │             │  task_events │  (DB Audit Trail)
       │             │    Table     │
       │             └──────────────┘
       ▼
┌──────────────┐
│   Response   │  (Eventual Consistency: Operation succeeds
│   to Client  │   even if event publishing fails)
└──────────────┘
```

### Event Types

| Event Type | Trigger | Payload |
|------------|---------|---------|
| `todo.task.created` | POST /api/tasks | Full task with tags |
| `todo.task.updated` | PATCH /api/tasks/{id} | Updated task |
| `todo.task.completed` | POST /api/tasks/{id}/complete | Task + next_task_id |
| `todo.task.deleted` | DELETE /api/tasks/{id} | Task ID + delete_series |

### CloudEvents Schema

```json
{
  "specversion": "1.0",
  "type": "todo.task.created",
  "source": "/todo-app/backend",
  "id": "uuid-v4",
  "time": "2026-01-30T12:00:00Z",
  "datacontenttype": "application/json",
  "subject": "task-uuid",
  "data": {
    "task_id": "uuid",
    "user_id": "uuid",
    "title": "Task title",
    "is_completed": false,
    "priority": 3,
    "tags": ["work", "urgent"],
    "timestamp": "2026-01-30T12:00:00Z"
  }
}
```

---

## Deployment Configuration

### Helm Values Structure

```yaml
# values-production.yaml (DOKS)
backend:
  replicas: 3
  image: registry.digitalocean.com/todo-app-registry/todo-backend:latest
  resources:
    requests: { memory: 512Mi, cpu: 250m }
    limits: { memory: 1Gi, cpu: 1000m }
  podAnnotations:
    dapr.io/enabled: "true"
    dapr.io/app-id: "todo-backend"
    dapr.io/app-port: "8000"

frontend:
  replicas: 2
  image: registry.digitalocean.com/todo-app-registry/todo-frontend:latest

ingress:
  enabled: true
  className: nginx
  host: todo.example.com
  tls:
    - secretName: todo-app-tls
      hosts: [todo.example.com]

dapr:
  enabled: true
  pubsubName: "todo-pubsub"
  taskEventsTopic: "task-events"

hpa:
  enabled: true
  backend: { min: 3, max: 10, cpuPercent: 70 }
  frontend: { min: 2, max: 5, cpuPercent: 70 }
```

### CI/CD Pipeline (GitHub Actions)

```
┌─────────────┐    ┌─────────────┐    ┌─────────────┐    ┌─────────────┐
│   Commit    │───▶│  Build &    │───▶│  Push to    │───▶│  Deploy to  │
│   to main   │    │  Test       │    │  DOCR       │    │  DOKS       │
└─────────────┘    └─────────────┘    └─────────────┘    └─────────────┘
                         │                                      │
                         ▼                                      ▼
                   pytest + lint              helm upgrade --install todo-app
```

---

## Observability Stack

### Metrics (Prometheus)

| Metric | Type | Labels |
|--------|------|--------|
| `http_requests_total` | Counter | method, endpoint, status |
| `http_request_duration_seconds` | Histogram | method, endpoint |
| `events_published_total` | Counter | event_type, status |
| `active_reminders` | Gauge | - |
| `tasks_total` | Gauge | status, priority |

### Logging (Structured JSON)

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

| Endpoint | Purpose | Response |
|----------|---------|----------|
| `/health` | Liveness probe | `{"status": "healthy"}` |
| `/health/ready` | Readiness probe | `{"status": "ready", "db": "ok", "dapr": "ok"}` |
| `/metrics` | Prometheus scrape | Prometheus text format |

---

## Security Configuration

### Pod Security

```yaml
securityContext:
  runAsNonRoot: true
  runAsUser: 1000
  fsGroup: 1000
  allowPrivilegeEscalation: false
  capabilities:
    drop: [ALL]
```

### Network Policies (Recommended)

```yaml
# Backend: Allow ingress from frontend and Dapr
# Frontend: Allow ingress from ingress controller only
# Egress: Allow to Neon PostgreSQL, Kafka, Dapr sidecar
```

### Secret Management

| Secret | Source | Injection |
|--------|--------|-----------|
| DATABASE_URL | Neon Dashboard | CI/CD `--set` |
| OPENAI_API_KEY | OpenAI Dashboard | CI/CD `--set` |
| AUTH_SECRET | Generated | CI/CD `--set` |
| DOCR credentials | DO API | K8s Secret |

---

## Scaling Strategy

### Horizontal Pod Autoscaler

| Component | Min | Max | CPU Target | Memory Target |
|-----------|-----|-----|------------|---------------|
| Backend | 3 | 10 | 70% | 80% |
| Frontend | 2 | 5 | 70% | 80% |

### Scale-Up Behavior
- 100% increase per 15 seconds OR +4 pods per 15 seconds (whichever is less)

### Scale-Down Behavior
- 50% decrease per 60 seconds (graceful)

---

## Disaster Recovery

### Data Persistence

| Data | Storage | Backup |
|------|---------|--------|
| User data | Neon PostgreSQL | Point-in-time recovery |
| Task events | Kafka (7 days) | DB audit table |
| Configuration | Git + Helm | Version controlled |

### Recovery Procedures

1. **Database**: Neon automated backups, point-in-time restore
2. **Application**: `helm rollback todo-app <revision>`
3. **Events**: Replay from `task_events` table if Kafka unavailable

---

## Performance Targets (SLOs)

| Metric | Target | Measurement |
|--------|--------|-------------|
| API Latency (p95) | < 500ms | Prometheus histogram |
| API Availability | 99.9% | Uptime monitoring |
| Event Publish Rate | 99.5% | events_published_total |
| Reminder Delivery | < 30s from trigger | APScheduler logs |
| Filter Query (1000 tasks) | < 1s | Application logs |

---

## Technology Stack Summary

| Layer | Technology | Version |
|-------|------------|---------|
| Frontend | Next.js | 14.x |
| Backend | FastAPI | 0.109+ |
| Database | PostgreSQL (Neon) | 15 |
| Event Bus | Apache Kafka | 2.6+ |
| Service Mesh | Dapr | 1.12+ |
| Container | Docker | 24+ |
| Orchestration | Kubernetes | 1.28+ |
| CI/CD | GitHub Actions | - |
| Monitoring | Prometheus | - |
| Ingress | NGINX | - |
| TLS | cert-manager | - |

---

**Version**: 1.0.0
**Last Updated**: 2026-01-30
