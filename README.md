# Cloud Infrastructure Platform

An end-to-end cloud infrastructure and platform engineering project built
to demonstrate practical skills in Python, Docker, Kubernetes, Terraform,
AWS, CI/CD, monitoring, and infrastructure automation.

## Project Goals

- Build and test a Python REST API.
- Containerize applications using Docker.
- Deploy and manage workloads on Kubernetes.
- Provision cloud infrastructure using Terraform.
- Deploy workloads to AWS EKS.
- Automate build and deployment workflows.
- Implement monitoring, logging, and reliability practices.
- Apply cloud security and infrastructure best practices.

## Technology Stack

| Area | Technologies |
|---|---|
| Application | Python, FastAPI |
| Testing | pytest, Ruff |
| Containers | Docker, Docker Compose |
| Orchestration | Kubernetes, Helm |
| Infrastructure as Code | Terraform |
| Cloud | AWS, later Azure |
| CI/CD | Jenkins, GitHub Actions |
| Monitoring | Prometheus, Grafana, CloudWatch |
| Version Control | Git, GitHub |

## Architecture

The architecture will evolve throughout the project, starting with
a local Python application and progressing toward a cloud-native
deployment on AWS EKS.

## Project Roadmap

1. Python application development and testing.
2. Docker containerization and PostgreSQL integration.
3. Local Kubernetes deployment.
4. Terraform and AWS networking foundations.
5. AWS EKS and ECR deployment.
6. CI/CD automation.
7. Monitoring, observability, and reliability.
8. Security improvements and Azure extension.

## Learning Approach

Each phase includes architecture explanations, implementation,
troubleshooting exercises, and interview preparation.

## Project Status

Currently setting up the repository and development environment.


## Architecture and Development Journey

This project demonstrates the development of a cloud-native payment processing platform using Python, FastAPI, Stripe, PostgreSQL, Docker, and CI/CD automation.

### 1. Application Architecture

The initial application provides REST API endpoints and a Stripe webhook endpoint.

```mermaid
%%{init: {"theme":"base","themeVariables":{"background":"#FFFFFF","primaryColor":"#DBEAFE","primaryTextColor":"#1E3A8A","primaryBorderColor":"#2563EB","lineColor":"#64748B","secondaryColor":"#DCFCE7","tertiaryColor":"#F3E8FF","fontFamily":"Arial","actorBkg":"#DBEAFE","actorBorder":"#2563EB","actorTextColor":"#1E3A8A","actorLineColor":"#64748B","signalColor":"#64748B","signalTextColor":"#334155","labelBoxBkgColor":"#FFF4E5","labelBoxBorderColor":"#D97706","labelTextColor":"#7C2D12"}}}%%
    U[Client / User] --> API[FastAPI Application]
    API --> HEALTH[Health Endpoint]
    API --> ITEMS[Items CRUD API]
    API --> WEBHOOK[Stripe Webhook Endpoint]
    WEBHOOK --> STRIPE[Stripe]
    API --> CONFIG[Application Configuration]
    CONFIG --> ENV[Environment Variables]
```

### 2. Database Architecture

SQLAlchemy provides the ORM layer between the Python application and PostgreSQL.

```mermaid
%%{init: {"theme":"base","themeVariables":{"background":"#FFFFFF","primaryColor":"#DBEAFE","primaryTextColor":"#1E3A8A","primaryBorderColor":"#2563EB","lineColor":"#64748B","secondaryColor":"#DCFCE7","tertiaryColor":"#F3E8FF","fontFamily":"Arial","actorBkg":"#DBEAFE","actorBorder":"#2563EB","actorTextColor":"#1E3A8A","actorLineColor":"#64748B","signalColor":"#64748B","signalTextColor":"#334155","labelBoxBkgColor":"#FFF4E5","labelBoxBorderColor":"#D97706","labelTextColor":"#7C2D12"}}}%%
    API[FastAPI] --> SERVICE[Service Layer]
    SERVICE --> REPO[Repository Layer]
    REPO --> ORM[SQLAlchemy ORM]
    ORM --> DB[(PostgreSQL)]
    DB --> PAYMENTS[Payments Table]
    DB --> EVENTS[Webhook Events Table]
```

### 3. Stripe Webhook Processing

The webhook service verifies Stripe signatures, prevents duplicate event processing, and persists successful payment information.

```mermaid
%%{init: {"theme":"base","themeVariables":{"background":"#FFFFFF","primaryColor":"#DBEAFE","primaryTextColor":"#1E3A8A","primaryBorderColor":"#2563EB","lineColor":"#64748B","secondaryColor":"#DCFCE7","tertiaryColor":"#F3E8FF","fontFamily":"Arial","actorBkg":"#DBEAFE","actorBorder":"#2563EB","actorTextColor":"#1E3A8A","actorLineColor":"#64748B","signalColor":"#64748B","signalTextColor":"#334155","labelBoxBkgColor":"#FFF4E5","labelBoxBorderColor":"#D97706","labelTextColor":"#7C2D12"}}}%%
sequenceDiagram
    participant S as Stripe
    participant API as FastAPI
    participant WS as Webhook Service
    participant ER as Event Repository
    participant H as Payment Handler
    participant PR as Payment Repository
    participant DB as PostgreSQL

    S->>API: POST /webhook
    API->>WS: Process event
    WS->>WS: Verify signature
    WS->>ER: Claim event ID
    ER->>DB: Check duplicate event

    alt New event
        WS->>H: Dispatch event
        H->>PR: Save payment
        PR->>DB: Insert or update payment
        WS->>ER: Mark processed
        API-->>S: HTTP 200
    else Duplicate event
        WS-->>API: Acknowledge duplicate
        API-->>S: HTTP 200
    end
```

### 4. Automated Testing

Pytest is used to validate application behavior, repositories, webhook handlers, and API routes.

```mermaid
%%{init: {"theme":"base","themeVariables":{"background":"#FFFFFF","primaryColor":"#DBEAFE","primaryTextColor":"#1E3A8A","primaryBorderColor":"#2563EB","lineColor":"#64748B","secondaryColor":"#DCFCE7","tertiaryColor":"#F3E8FF","fontFamily":"Arial","actorBkg":"#DBEAFE","actorBorder":"#2563EB","actorTextColor":"#1E3A8A","actorLineColor":"#64748B","signalColor":"#64748B","signalTextColor":"#334155","labelBoxBkgColor":"#FFF4E5","labelBoxBorderColor":"#D97706","labelTextColor":"#7C2D12"}}}%%
    TEST[Pytest Test Suite]
    TEST --> UNIT[Unit Tests]
    TEST --> REPO[Repository Tests]
    TEST --> HANDLER[Handler Tests]
    TEST --> API[API Tests]
    TEST --> INTEGRATION[Integration Tests]
    UNIT --> RESULTS[Test Results]
    REPO --> RESULTS
    HANDLER --> RESULTS
    API --> RESULTS
    INTEGRATION --> RESULTS
```

### 5. CI/CD Pipeline

GitHub Actions and Jenkins automate testing and build validation.

```mermaid
%%{init: {"theme":"base","themeVariables":{"background":"#FFFFFF","primaryColor":"#DBEAFE","primaryTextColor":"#1E3A8A","primaryBorderColor":"#2563EB","lineColor":"#64748B","secondaryColor":"#DCFCE7","tertiaryColor":"#F3E8FF","fontFamily":"Arial","actorBkg":"#DBEAFE","actorBorder":"#2563EB","actorTextColor":"#1E3A8A","actorLineColor":"#64748B","signalColor":"#64748B","signalTextColor":"#334155","labelBoxBkgColor":"#FFF4E5","labelBoxBorderColor":"#D97706","labelTextColor":"#7C2D12"}}}%%
    DEV[Developer] --> GIT[Git Commit and Push]
    GIT --> GH[GitHub Repository]
    GH --> GA[GitHub Actions]
    GH --> J[Jenkins]

    GA --> GAT[Run Automated Tests]
    J --> JT[Install Dependencies]
    JT --> DB[Connect to PostgreSQL]
    DB --> PT[Run Pytest]
    PT --> REPORT[Publish JUnit and Coverage]
```

### 6. Docker Architecture

Docker Compose runs the FastAPI application and PostgreSQL database in separate containers.

```mermaid
%%{init: {"theme":"base","themeVariables":{"background":"#FFFFFF","primaryColor":"#DBEAFE","primaryTextColor":"#1E3A8A","primaryBorderColor":"#2563EB","lineColor":"#64748B","secondaryColor":"#DCFCE7","tertiaryColor":"#F3E8FF","fontFamily":"Arial","actorBkg":"#DBEAFE","actorBorder":"#2563EB","actorTextColor":"#1E3A8A","actorLineColor":"#64748B","signalColor":"#64748B","signalTextColor":"#334155","labelBoxBkgColor":"#FFF4E5","labelBoxBorderColor":"#D97706","labelTextColor":"#7C2D12"}}}%%
    CLIENT[API Client] --> HOST[Mac Host]
    HOST --> API_PORT[localhost:8000]
    HOST --> DB_PORT[localhost:5434]

    subgraph DOCKER[Docker Compose]
        API[cloud-platform-api]
        DB[(cloud-platform-db)]
        VOL[(Persistent PostgreSQL Volume)]
        API --> DB
        DB --> VOL
    end

    API_PORT --> API
    DB_PORT --> DB
```

### 7. Database Migration Management

Alembic manages database schema changes using version-controlled migration files.

```mermaid
%%{init: {"theme":"base","themeVariables":{"background":"#FFFFFF","primaryColor":"#DBEAFE","primaryTextColor":"#1E3A8A","primaryBorderColor":"#2563EB","lineColor":"#64748B","secondaryColor":"#DCFCE7","tertiaryColor":"#F3E8FF","fontFamily":"Arial","actorBkg":"#DBEAFE","actorBorder":"#2563EB","actorTextColor":"#1E3A8A","actorLineColor":"#64748B","signalColor":"#64748B","signalTextColor":"#334155","labelBoxBkgColor":"#FFF4E5","labelBoxBorderColor":"#D97706","labelTextColor":"#7C2D12"}}}%%
    MODELS[SQLAlchemy Models] --> META[Base Metadata]
    META --> ALEMBIC[Alembic Autogenerate]
    EMPTY[(Empty Test Database)] --> ALEMBIC
    ALEMBIC --> MIGRATION[Migration Python File]
    MIGRATION --> UPGRADE[alembic upgrade head]
    UPGRADE --> DB[(PostgreSQL Schema)]
```

### 8. Complete Platform Overview

```mermaid
%%{init: {"theme":"base","themeVariables":{"background":"#FFFFFF","primaryColor":"#DBEAFE","primaryTextColor":"#1E3A8A","primaryBorderColor":"#2563EB","lineColor":"#64748B","secondaryColor":"#DCFCE7","tertiaryColor":"#F3E8FF","fontFamily":"Arial","actorBkg":"#DBEAFE","actorBorder":"#2563EB","actorTextColor":"#1E3A8A","actorLineColor":"#64748B","signalColor":"#64748B","signalTextColor":"#334155","labelBoxBkgColor":"#FFF4E5","labelBoxBorderColor":"#D97706","labelTextColor":"#7C2D12"}}}%%
    CLIENT[API Client]
    STRIPE[Stripe]
    GH[GitHub Repository]

    subgraph APPLICATION[Application Layer]
        API[FastAPI]
        WS[Webhook Service]
        PH[Payment Handler]
        REPO[Repositories]
    end

    subgraph DATABASE[Data Layer]
        ORM[SQLAlchemy]
        PG[(PostgreSQL)]
    end

    subgraph DEVOPS[DevOps and Automation]
        TEST[Pytest]
        GHA[GitHub Actions]
        JENKINS[Jenkins]
        DOCKER[Docker Compose]
        ALEMBIC[Alembic]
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
    DOCKER --> API
    ALEMBIC --> PG
```

## Technology Stack

| Category | Technologies |
|---|---|
| Programming | Python |
| API Framework | FastAPI |
| Payment Integration | Stripe |
| Database | PostgreSQL |
| ORM | SQLAlchemy |
| Database Migrations | Alembic |
| Testing | Pytest |
| CI/CD | GitHub Actions, Jenkins |
| Containerization | Docker, Docker Compose |
| Version Control | Git, GitHub |

## Development Roadmap

- [x] FastAPI application development
- [x] Stripe webhook integration
- [x] PostgreSQL persistence
- [x] Webhook idempotency
- [x] Automated testing
- [x] GitHub Actions CI
- [x] Jenkins CI pipeline
- [x] Docker containerization
- [x] Initial Alembic migration generated
- [ ] Validate Alembic migration
- [ ] Publish Docker image to GitHub Container Registry
- [ ] Deploy application to AWS
- [ ] Provision AWS infrastructure using Terraform
- [ ] Implement production monitoring and alerting