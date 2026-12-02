# Cloud Infrastructure Platform

An end-to-end cloud infrastructure and platform engineering project demonstrating practical skills in Python, FastAPI, Stripe, PostgreSQL, Docker, Kubernetes, Terraform, AWS, CI/CD, monitoring, and infrastructure automation.

The project evolves from a locally developed Python application into a cloud-native platform with automated testing, containerization, infrastructure as code, and cloud deployment.

---

## Project Goals

- Build and test a Python REST API.
- Integrate Stripe payment processing and webhook handling.
- Implement reliable database persistence using PostgreSQL.
- Containerize applications using Docker and Docker Compose.
- Deploy and manage workloads on Kubernetes.
- Provision cloud infrastructure using Terraform.
- Deploy workloads to AWS EKS.
- Automate build and deployment workflows.
- Implement monitoring, logging, and reliability practices.
- Apply cloud security and infrastructure best practices.

---

## Technology Stack

| Area | Technologies |
|---|---|
| Programming | Python |
| API Framework | FastAPI, Uvicorn |
| Payment Integration | Stripe |
| Database | PostgreSQL |
| ORM | SQLAlchemy |
| Database Migrations | Alembic |
| Testing | Pytest, pytest-cov |
| Containers | Docker, Docker Compose |
| Orchestration | Kubernetes, Helm |
| Infrastructure as Code | Terraform |
| Cloud | AWS, later Azure |
| CI/CD | Jenkins, GitHub Actions |
| Monitoring | Prometheus, Grafana, CloudWatch |
| Version Control | Git, GitHub |

---

## Architecture and Development Journey

This section documents the evolution of the platform, from the initial Python application through database integration, webhook processing, automated testing, CI/CD, Docker, and database migration management.

### 1. Application Architecture

The initial application provides REST API endpoints, health checks, item CRUD operations, and a Stripe webhook endpoint.

```mermaid
%%{init: {"theme":"base","themeVariables":{"background":"#FFFFFF","primaryTextColor":"#1E293B","lineColor":"#64748B","fontFamily":"Arial"}}}%%
flowchart TD
    U["Client / User"] --> API["FastAPI Application"]

    API --> HEALTH["Health Endpoint"]
    API --> ITEMS["Items CRUD API"]
    API --> WEBHOOK["Stripe Webhook Endpoint"]

    WEBHOOK --> STRIPE["Stripe"]

    API --> CONFIG["Application Configuration"]
    CONFIG --> ENV["Environment Variables"]

    classDef app fill:#DBEAFE,stroke:#2563EB,color:#1E3A8A,stroke-width:2px
    classDef payment fill:#F3E8FF,stroke:#9333EA,color:#581C87,stroke-width:2px
    classDef support fill:#F1F5F9,stroke:#64748B,color:#334155,stroke-width:1.5px

    class API,HEALTH,ITEMS app
    class WEBHOOK,STRIPE payment
    class U,CONFIG,ENV support
```

**Key components:**

- FastAPI provides HTTP endpoints.
- Uvicorn runs the application server.
- Environment variables manage application configuration.
- Stripe sends webhook notifications.
- API endpoints handle client requests.

### 2. Database Architecture

SQLAlchemy provides the ORM layer between the Python application and PostgreSQL.

The repository pattern separates database operations from application business logic.

```mermaid
%%{init: {"theme":"base","themeVariables":{"background":"#FFFFFF","primaryTextColor":"#1E293B","lineColor":"#64748B","fontFamily":"Arial"}}}%%
flowchart TD
    API["FastAPI Application"] --> SERVICE["Application Services"]
    SERVICE --> REPO["Repository Layer"]
    REPO --> ORM["SQLAlchemy ORM"]
    ORM --> DB[("PostgreSQL")]

    DB --> PAYMENTS["Payments Table"]
    DB --> EVENTS["Webhook Events Table"]

    PAYMENTS --> P1["Payment Intent ID"]
    PAYMENTS --> P2["Amount / Currency"]
    PAYMENTS --> P3["Payment Status"]

    EVENTS --> E1["Stripe Event ID"]
    EVENTS --> E2["Event Type"]
    EVENTS --> E3["Processing Status"]

    classDef app fill:#DBEAFE,stroke:#2563EB,color:#1E3A8A,stroke-width:2px
    classDef business fill:#F3E8FF,stroke:#9333EA,color:#581C87,stroke-width:2px
    classDef database fill:#DCFCE7,stroke:#16A34A,color:#14532D,stroke-width:2px

    class API,SERVICE,REPO,ORM app
    class PAYMENTS,EVENTS,P1,P2,P3,E1,E2,E3 business
    class DB database
```

**Key components:**

- SQLAlchemy ORM maps Python models to database tables.
- Payment repository manages payment persistence.
- Webhook event repository manages event tracking.
- PostgreSQL stores payment and webhook records.

### 3. Stripe Webhook Processing

The webhook service verifies Stripe signatures, prevents duplicate event processing, and persists successful payment information.

```mermaid
%%{init: {"theme":"base","themeVariables":{"background":"#FFFFFF","primaryColor":"#DBEAFE","primaryTextColor":"#1E293B","primaryBorderColor":"#2563EB","lineColor":"#64748B","secondaryColor":"#DCFCE7","tertiaryColor":"#F3E8FF","actorBkg":"#DBEAFE","actorBorder":"#2563EB","actorTextColor":"#1E3A8A","actorLineColor":"#64748B","signalColor":"#64748B","signalTextColor":"#334155","labelBoxBkgColor":"#FFEDD5","labelBoxBorderColor":"#EA580C","labelTextColor":"#7C2D12","fontFamily":"Arial"}}}%%
sequenceDiagram
    participant S as Stripe
    participant API as FastAPI
    participant WS as Webhook Service
    participant ER as Event Repository
    participant H as Payment Handler
    participant PR as Payment Repository
    participant DB as PostgreSQL

    S->>API: POST /webhook + Signature
    API->>WS: Process event
    WS->>WS: Verify signature

    alt Invalid signature
        WS-->>API: Signature error
        API-->>S: HTTP 400
    else Valid signature
        WS->>ER: Claim event ID
        ER->>DB: Insert event / check duplicate

        alt New event
            WS->>H: Dispatch event
            H->>PR: Save payment
            PR->>DB: Insert or update payment
            DB-->>PR: Payment saved
            H-->>WS: Processing result
            WS->>ER: Mark event processed
            ER->>DB: Update event status
            WS-->>API: Success
            API-->>S: HTTP 200
        else Duplicate event
            ER-->>WS: Already processed
            WS-->>API: Duplicate acknowledged
            API-->>S: HTTP 200
        end
    end
```

**Key reliability features:**

- Signature verification validates incoming webhook requests.
- Event-level idempotency prevents duplicate event processing.
- Event tracking records webhook processing status.
- Payment persistence stores successful payment information.
- Repository-level upsert protects against duplicate PaymentIntent records.

A synthetic webhook was successfully tested locally, including a duplicate event delivery.

### 4. Automated Testing Architecture

Pytest validates application behavior, database repositories, webhook handlers, and API routes.

```mermaid
%%{init: {"theme":"base","themeVariables":{"background":"#FFFFFF","primaryTextColor":"#1E293B","lineColor":"#64748B","fontFamily":"Arial"}}}%%
flowchart TD
    DEV["Developer"] --> TEST["Pytest Test Suite"]

    TEST --> UNIT["Unit Tests"]
    TEST --> REPO["Repository Tests"]
    TEST --> HANDLER["Webhook Handler Tests"]
    TEST --> API["API / Webhook Route Tests"]
    TEST --> INTEGRATION["Stripe Integration Tests"]

    UNIT --> RESULT["Test Results"]
    REPO --> RESULT
    HANDLER --> RESULT
    API --> RESULT
    INTEGRATION --> RESULT

    RESULT --> REPORT["JUnit XML / Coverage Report"]

    classDef testing fill:#FFEDD5,stroke:#EA580C,color:#7C2D12,stroke-width:2px
    classDef integration fill:#F3E8FF,stroke:#9333EA,color:#581C87,stroke-width:2px
    classDef results fill:#DCFCE7,stroke:#16A34A,color:#14532D,stroke-width:2px
    classDef support fill:#F1F5F9,stroke:#64748B,color:#334155

    class TEST,UNIT,REPO,HANDLER,API testing
    class INTEGRATION integration
    class RESULT,REPORT results
    class DEV support
```

**Testing coverage includes:**

- Webhook service tests.
- Webhook event repository tests.
- Payment repository tests.
- Payment handler tests.
- API and webhook route tests.
- Stripe integration tests.

### 5. CI/CD Pipeline

GitHub Actions and Jenkins automate testing and build validation.

```mermaid
%%{init: {"theme":"base","themeVariables":{"background":"#FFFFFF","primaryTextColor":"#1E293B","lineColor":"#64748B","fontFamily":"Arial"}}}%%
flowchart TD
    DEV["Developer"] --> CODE["Write Python Code"]
    CODE --> GIT["Git Commit"]
    GIT --> GH["GitHub Repository"]

    GH --> GA["GitHub Actions"]
    GH --> JENKINS["Jenkins Pipeline"]

    GA --> GA_TEST["Install Dependencies"]
    GA_TEST --> GA_PYTEST["Run Pytest"]
    GA_PYTEST --> GA_RESULT["Publish Test Result"]

    JENKINS --> CHECK["Checkout Code"]
    CHECK --> INSTALL["Install Dependencies"]
    INSTALL --> DB["Connect to PostgreSQL"]
    DB --> RUN["Run Pytest"]
    RUN --> REPORT["Publish JUnit and Coverage"]

    GA_RESULT --> STATUS["Build Status"]
    REPORT --> STATUS

    classDef developer fill:#F1F5F9,stroke:#64748B,color:#334155
    classDef git fill:#DBEAFE,stroke:#2563EB,color:#1E3A8A,stroke-width:2px
    classDef cicd fill:#FFEDD5,stroke:#EA580C,color:#7C2D12,stroke-width:2px
    classDef results fill:#DCFCE7,stroke:#16A34A,color:#14532D,stroke-width:2px

    class DEV,CODE developer
    class GIT,GH git
    class GA,JENKINS,GA_TEST,GA_PYTEST,CHECK,INSTALL,DB,RUN cicd
    class GA_RESULT,REPORT,STATUS results
```

**CI/CD capabilities:**

- GitHub Actions executes automated CI workflows.
- Jenkins checks out the repository and executes tests.
- PostgreSQL provides the test database.
- JUnit XML publishes test results.
- Coverage reports help evaluate test coverage.

### 6. Docker Architecture

Docker Compose runs the FastAPI application and PostgreSQL database in separate containers.

```mermaid
%%{init: {"theme":"base","themeVariables":{"background":"#FFFFFF","primaryTextColor":"#1E293B","lineColor":"#64748B","fontFamily":"Arial"}}}%%
flowchart TD
    USER["Browser / API Client"] --> HOST["MacBook Pro"]

    HOST --> PORT1["localhost:8000"]
    HOST --> PORT2["localhost:5434"]

    subgraph DOCKER["Docker Compose Environment"]
        API["cloud-platform-api"]
        DB[("cloud-platform-db")]
        VOL[("postgres_data Volume")]

        API -->|"DATABASE_URL uses db:5432"| DB
        DB --> VOL
    end

    PORT1 --> API
    PORT2 --> DB

    API --> FASTAPI["FastAPI + Uvicorn"]
    DB --> PG["PostgreSQL 15"]

    classDef client fill:#F1F5F9,stroke:#64748B,color:#334155
    classDef infrastructure fill:#CCFBF1,stroke:#0D9488,color:#134E4A,stroke-width:2px
    classDef database fill:#DCFCE7,stroke:#16A34A,color:#14532D,stroke-width:2px

    class USER,HOST,PORT1,PORT2 client
    class API,FASTAPI infrastructure
    class DB,PG,VOL database

    style DOCKER fill:#F0FDFA,stroke:#0D9488,stroke-width:2px,color:#134E4A
```

**Docker configuration:**

| Component | Configuration |
|---|---|
| API container | `cloud-platform-api` |
| API host port | `8000` |
| Database container | `cloud-platform-db` |
| Database host port | `5434` |
| Database internal port | `5432` |
| Database name | `stripe_billing_docker` |
| Persistent volume | `postgres_data` |

The API container connects to PostgreSQL using the Docker Compose service hostname `db` and internal port `5432`.

### 7. Database Migration Management

Alembic manages database schema changes using version-controlled migration files.

The initial migration has been generated from the SQLAlchemy models for the `payments` and `webhook_events` tables.

```mermaid
%%{init: {"theme":"base","themeVariables":{"background":"#FFFFFF","primaryTextColor":"#1E293B","lineColor":"#64748B","fontFamily":"Arial"}}}%%
flowchart TD
    MODELS["SQLAlchemy Models"]

    MODELS --> PAYMENT["Payment Model"]
    MODELS --> WEBHOOK["WebhookEvent Model"]

    PAYMENT --> META["Base Metadata"]
    WEBHOOK --> META

    META --> ALEMBIC["Alembic Autogenerate"]

    EMPTY[("Empty Migration Test Database")] --> COMPARE["Compare Database Schema"]
    ALEMBIC --> COMPARE

    COMPARE --> MIGRATION["Generate Migration Python File"]
    MIGRATION --> UPGRADE["alembic upgrade head"]
    UPGRADE --> TABLES[("Payments + Webhook Events Tables")]

    classDef models fill:#DBEAFE,stroke:#2563EB,color:#1E3A8A,stroke-width:2px
    classDef migration fill:#FFEDD5,stroke:#EA580C,color:#7C2D12,stroke-width:2px
    classDef database fill:#DCFCE7,stroke:#16A34A,color:#14532D,stroke-width:2px

    class MODELS,PAYMENT,WEBHOOK,META models
    class ALEMBIC,COMPARE,MIGRATION,UPGRADE migration
    class EMPTY,TABLES database
```

**Migration workflow:**

1. Define database models using SQLAlchemy.
2. Register models with the declarative metadata.
3. Generate migration scripts using Alembic autogenerate.
4. Review migration scripts before execution.
5. Apply migrations using `alembic upgrade head`.

The initial migration has been generated and is awaiting validation against the temporary migration test database.

### 8. Complete Platform Architecture

The following diagram provides a conceptual overview of the application, database, payment processing, CI/CD, container infrastructure, and database migration management.

```mermaid
%%{init: {"theme":"base","themeVariables":{"background":"#FFFFFF","primaryTextColor":"#1E293B","lineColor":"#64748B","fontFamily":"Arial"}}}%%
flowchart TB
    CLIENT["API Client"]
    STRIPE["Stripe Platform"]
    GH["GitHub Repository"]

    subgraph APPLICATION["Application Layer"]
        API["FastAPI"]
        WS["Webhook Service"]
        PH["Payment Handler"]
        REPO["Repositories"]
    end

    subgraph DATABASE["Data Layer"]
        ORM["SQLAlchemy"]
        PG[("PostgreSQL")]
    end

    subgraph DEVOPS["Quality and Delivery"]
        TEST["Pytest"]
        GHA["GitHub Actions"]
        JENKINS["Jenkins"]
    end

    subgraph MIGRATIONS["Database Versioning"]
        MODELS["SQLAlchemy Models"]
        ALEMBIC["Alembic"]
        VERSION["Migration Files"]
    end

    subgraph INFRASTRUCTURE["Container Infrastructure"]
        DOCKER["Dockerfile"]
        COMPOSE["Docker Compose"]
        API_C["API Container"]
        DB_C["PostgreSQL Container"]
    end

    CLIENT --> API
    STRIPE --> API

    API --> WS
    WS --> PH
    PH --> REPO
    REPO --> ORM
    ORM --> PG

    GH --> TEST
    GH --> GHA
    GH --> JENKINS

    TEST --> GHA
    TEST --> JENKINS

    MODELS --> ALEMBIC
    ALEMBIC --> VERSION

    DOCKER --> COMPOSE
    COMPOSE --> API_C
    COMPOSE --> DB_C
    API_C --> DB_C

    classDef application fill:#DBEAFE,stroke:#2563EB,color:#1E3A8A,stroke-width:2px
    classDef payment fill:#F3E8FF,stroke:#9333EA,color:#581C87,stroke-width:2px
    classDef database fill:#DCFCE7,stroke:#16A34A,color:#14532D,stroke-width:2px
    classDef devops fill:#FFEDD5,stroke:#EA580C,color:#7C2D12,stroke-width:2px
    classDef infrastructure fill:#CCFBF1,stroke:#0D9488,color:#134E4A,stroke-width:2px
    classDef support fill:#F1F5F9,stroke:#64748B,color:#334155

    class CLIENT,API,WS,REPO,ORM application
    class STRIPE,PH payment
    class PG database
    class GH,TEST,GHA,JENKINS devops
    class DOCKER,COMPOSE,API_C,DB_C infrastructure
    class MODELS,ALEMBIC,VERSION support

    style APPLICATION fill:#EFF6FF,stroke:#2563EB,stroke-width:2px,color:#1E3A8A
    style DATABASE fill:#F0FDF4,stroke:#16A34A,stroke-width:2px,color:#14532D
    style DEVOPS fill:#FFF7ED,stroke:#EA580C,stroke-width:2px,color:#7C2D12
    style MIGRATIONS fill:#F1F5F9,stroke:#64748B,stroke-width:2px,color:#334155
    style INFRASTRUCTURE fill:#F0FDFA,stroke:#0D9488,stroke-width:2px,color:#134E4A
```

---

## Development Roadmap

### Completed

- [x] FastAPI application development
- [x] Stripe webhook integration
- [x] PostgreSQL persistence
- [x] Webhook signature verification
- [x] Webhook event idempotency
- [x] Payment repository and handler
- [x] Automated testing with Pytest
- [x] GitHub Actions CI
- [x] Jenkins CI pipeline
- [x] Docker containerization
- [x] Docker Compose PostgreSQL integration
- [x] Initial Alembic migration generated
- [x] Architecture documentation and diagrams

### In Progress

- [ ] Validate Alembic migration against temporary database
- [ ] Register existing Docker database with Alembic
- [ ] Integrate Alembic migrations into application startup

### Planned

- [ ] Publish Docker image to GitHub Container Registry
- [ ] Deploy application to AWS
- [ ] Provision AWS infrastructure using Terraform
- [ ] Deploy workloads to AWS EKS
- [ ] Implement Kubernetes Helm charts
- [ ] Add Prometheus and Grafana monitoring
- [ ] Implement CloudWatch logging and alerting
- [ ] Improve cloud security and infrastructure automation
- [ ] Extend the platform to Azure

---

## Learning Approach

Each development phase includes:

- Architecture and design explanations.
- Hands-on implementation.
- Automated testing.
- Troubleshooting exercises.
- Infrastructure and deployment practices.
- Technical interview preparation.

---

## Project Status

The platform currently has a working local FastAPI application, Stripe webhook processing, PostgreSQL persistence, automated CI pipelines, and Docker Compose containerization.

Alembic has been initialized and the first database migration generated. The next step is to validate the migration against the temporary database before registering the existing application database.

The longer-term goal is to evolve this project into a production-oriented cloud-native platform deployed on AWS using Terraform, Docker, Kubernetes, and automated CI/CD.
