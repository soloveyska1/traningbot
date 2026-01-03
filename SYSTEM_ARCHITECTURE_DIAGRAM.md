# System Architecture Diagram - AI Fitness Coach

## High-Level Architecture

```
┌─────────────────────────────────────────────────────────────────────────┐
│                         CLIENT APPLICATIONS                              │
├─────────────────────────────────────────────────────────────────────────┤
│                                                                          │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐                  │
│  │   Web App    │  │  iOS App     │  │ Android App  │                  │
│  │  (Next.js)   │  │ (React       │  │ (React       │                  │
│  │              │  │  Native)     │  │  Native)     │                  │
│  └──────┬───────┘  └──────┬───────┘  └──────┬───────┘                  │
│         │                 │                 │                           │
│         └─────────────────┼─────────────────┘                           │
│                           │                                             │
└───────────────────────────┼─────────────────────────────────────────────┘
                            │
                            │ HTTPS / WSS
                            │
┌───────────────────────────▼─────────────────────────────────────────────┐
│                         API GATEWAY                                      │
│  ┌────────────────────────────────────────────────────────────────┐    │
│  │  Kong / AWS API Gateway                                        │    │
│  │  - Rate limiting                                               │    │
│  │  - Authentication (JWT validation)                             │    │
│  │  - Request routing                                             │    │
│  │  - TLS termination                                             │    │
│  └────────────────────────────────────────────────────────────────┘    │
└───────────────────────────┬─────────────────────────────────────────────┘
                            │
            ┌───────────────┼───────────────┐
            │               │               │
┌───────────▼─────┐ ┌───────▼──────┐ ┌─────▼──────────┐
│  REST API       │ │  WebSocket   │ │  GraphQL API   │
│  Service        │ │  Service     │ │  (Future)      │
│  (FastAPI)      │ │  (Socket.io) │ │                │
└───────┬─────────┘ └───────┬──────┘ └────────────────┘
        │                   │
        │                   │
┌───────┴───────────────────┴─────────────────────────────────────────────┐
│                      MICROSERVICES LAYER                                 │
├─────────────────────────────────────────────────────────────────────────┤
│                                                                          │
│  ┌────────────────┐  ┌────────────────┐  ┌────────────────┐            │
│  │ User Service   │  │ Program        │  │ Workout        │            │
│  │                │  │ Generator      │  │ Session        │            │
│  │ - Auth         │  │ Service        │  │ Service        │            │
│  │ - Profiles     │  │                │  │                │            │
│  │ - Medical      │  │ - AI Program   │  │ - Live         │            │
│  │   Screening    │  │   Generation   │  │   Tracking     │            │
│  └────────────────┘  └────────────────┘  └────────────────┘            │
│                                                                          │
│  ┌────────────────┐  ┌────────────────┐  ┌────────────────┐            │
│  │ Progress       │  │ Adaptive       │  │ Motivation     │            │
│  │ Tracking       │  │ Engine         │  │ Service        │            │
│  │ Service        │  │ Service        │  │                │            │
│  │                │  │                │  │ - Check-ins    │            │
│  │ - Analytics    │  │ - Real-time    │  │ - AI Coach     │            │
│  │ - Metrics      │  │   Adaptation   │  │   Chat         │            │
│  └────────────────┘  └────────────────┘  └────────────────┘            │
│                                                                          │
│  ┌────────────────┐  ┌────────────────┐  ┌────────────────┐            │
│  │ Recovery       │  │ Nutrition      │  │ Exercise       │            │
│  │ Service        │  │ Service        │  │ Library        │            │
│  │                │  │                │  │ Service        │            │
│  │ - HRV/Sleep    │  │ - Meal Plans   │  │                │            │
│  │ - Readiness    │  │ - Macro Calc   │  │ - Search       │            │
│  └────────────────┘  └────────────────┘  └────────────────┘            │
│                                                                          │
└──────────┬──────────────────────┬────────────────────┬──────────────────┘
           │                      │                    │
           │                      │                    │
┌──────────▼──────────┐  ┌────────▼────────┐  ┌───────▼──────────┐
│  AI/ML Services     │  │  Data Layer     │  │  External        │
│                     │  │                 │  │  Integrations    │
├─────────────────────┤  ├─────────────────┤  ├──────────────────┤
│                     │  │                 │  │                  │
│ ┌─────────────────┐ │  │ ┌─────────────┐ │  │ ┌──────────────┐ │
│ │ LLM Gateway     │ │  │ │ PostgreSQL  │ │  │ │ Anthropic    │ │
│ │                 │ │  │ │ (Primary DB)│ │  │ │ Claude API   │ │
│ │ - Claude API    │ │  │ └─────────────┘ │  │ └──────────────┘ │
│ │ - GPT-4 API     │ │  │                 │  │                  │
│ │ - Prompt Mgmt   │ │  │ ┌─────────────┐ │  │ ┌──────────────┐ │
│ │ - Response      │ │  │ │ TimescaleDB │ │  │ │ HealthKit    │ │
│ │   Parsing       │ │  │ │ (Time-series│ │  │ │ / Google Fit │ │
│ └─────────────────┘ │  │ │  metrics)   │ │  │ └──────────────┘ │
│                     │  │ └─────────────┘ │  │                  │
│ ┌─────────────────┐ │  │                 │  │ ┌──────────────┐ │
│ │ ML Inference    │ │  │ ┌─────────────┐ │  │ │ Whoop /      │ │
│ │                 │ │  │ │ Redis       │ │  │ │ Oura Ring    │ │
│ │ - Fatigue       │ │  │ │ (Cache)     │ │  │ │ APIs         │ │
│ │   Prediction    │ │  │ └─────────────┘ │  │ └──────────────┘ │
│ │ - Plateau       │ │  │                 │  │                  │
│ │   Detection     │ │  │ ┌─────────────┐ │  │ ┌──────────────┐ │
│ │ - Recovery      │ │  │ │ Pinecone    │ │  │ │ Stripe       │ │
│ │   Scoring       │ │  │ │ (Vector DB) │ │  │ │ (Payments)   │ │
│ └─────────────────┘ │  │ └─────────────┘ │  │ └──────────────┘ │
│                     │  │                 │  │                  │
│ ┌─────────────────┐ │  │ ┌─────────────┐ │  │                  │
│ │ Computer Vision │ │  │ │ S3          │ │  │                  │
│ │                 │ │  │ │ (Media      │ │  │                  │
│ │ - Form Analysis │ │  │ │  Storage)   │ │  │                  │
│ │ - Pose          │ │  │ └─────────────┘ │  │                  │
│ │   Estimation    │ │  │                 │  │                  │
│ └─────────────────┘ │  └─────────────────┘  └──────────────────┘
│                     │
│ ┌─────────────────┐ │
│ │ Vector          │ │
│ │ Embeddings      │ │
│ │                 │ │
│ │ - Exercise      │ │
│ │   Similarity    │ │
│ │ - RAG Context   │ │
│ └─────────────────┘ │
└─────────────────────┘
           │
           │
┌──────────▼──────────────────────────────────────────────────────────────┐
│                     BACKGROUND JOBS & WORKERS                            │
├─────────────────────────────────────────────────────────────────────────┤
│                                                                          │
│  ┌────────────────┐  ┌────────────────┐  ┌────────────────┐            │
│  │ Celery Workers │  │ Scheduled Jobs │  │ Event           │            │
│  │                │  │ (Cron)         │  │ Processors      │            │
│  │ - Async AI     │  │                │  │                │            │
│  │   Generation   │  │ - Daily        │  │ - Workout      │            │
│  │ - Analytics    │  │   Analytics    │  │   Events       │            │
│  │ - Emails       │  │ - Weekly       │  │ - Progress     │            │
│  │                │  │   Reviews      │  │   Events       │            │
│  └────────────────┘  └────────────────┘  └────────────────┘            │
│                                                                          │
│  ┌────────────────────────────────────────────────────────────┐         │
│  │ Redis / Kafka (Message Queue)                              │         │
│  └────────────────────────────────────────────────────────────┘         │
└─────────────────────────────────────────────────────────────────────────┘
           │
           │
┌──────────▼──────────────────────────────────────────────────────────────┐
│                     MONITORING & OBSERVABILITY                           │
├─────────────────────────────────────────────────────────────────────────┤
│                                                                          │
│  ┌────────────┐  ┌──────────┐  ┌──────────┐  ┌───────────┐             │
│  │ Datadog    │  │ Sentry   │  │ ELK      │  │ Prometheus│             │
│  │ (APM)      │  │ (Errors) │  │ (Logs)   │  │ + Grafana │             │
│  └────────────┘  └──────────┘  └──────────┘  └───────────┘             │
└─────────────────────────────────────────────────────────────────────────┘
```

## Data Flow Diagrams

### 1. User Onboarding Flow

```
┌─────────┐
│  User   │
└────┬────┘
     │
     │ 1. Register
     ▼
┌─────────────┐
│ User Service│───────────────┐
└─────┬───────┘               │
      │                       │ Store user
      │ 2. Medical Screening  │
      ▼                       ▼
┌─────────────┐         ┌──────────┐
│ Medical     │────────▶│PostgreSQL│
│ Screening   │         └──────────┘
└─────┬───────┘
      │
      │ 3. Fitness Assessment
      ▼
┌─────────────┐
│ Assessment  │
│ Service     │
└─────┬───────┘
      │
      │ 4. Goals & Preferences
      ▼
┌─────────────┐
│ Goals       │
│ Service     │
└─────┬───────┘
      │
      │ 5. Generate Program
      ▼
┌─────────────┐      ┌─────────────┐      ┌──────────┐
│ Program     │─────▶│ LLM Gateway │─────▶│ Claude   │
│ Generator   │      └─────────────┘      │ API      │
└─────┬───────┘            ▲              └──────────┘
      │                    │
      │                    │ AI Response
      │ 6. Program Ready   │
      ▼                    ▼
┌─────────────┐      ┌─────────────┐
│    User     │◀─────│  Program    │
│  Dashboard  │      │  Storage    │
└─────────────┘      └─────────────┘
```

### 2. Workout Session Flow (Real-time)

```
┌──────────┐
│   User   │
│ (Mobile) │
└────┬─────┘
     │
     │ 1. Start Workout
     ▼
┌──────────────────┐                ┌───────────────┐
│ Workout Session  │───WebSocket───▶│   Session     │
│    Service       │                │   Manager     │
└────┬─────────────┘                └───────────────┘
     │                                      │
     │ 2. Log Set                           │
     ▼                                      │
┌──────────────────┐                        │
│  Real-time       │                        │
│  Validation      │                        │
└────┬─────────────┘                        │
     │                                      │
     │ 3. Should Adapt?                     │
     ▼                                      │
┌──────────────────┐     ┌────────────┐    │
│  Adaptive Engine │────▶│  ML Model  │    │
│                  │     │ (Fatigue)  │    │
└────┬─────────────┘     └────────────┘    │
     │                                      │
     │ If needed: AI adaptation             │
     ▼                                      │
┌──────────────────┐     ┌────────────┐    │
│   LLM Gateway    │────▶│   Claude   │    │
│                  │     └────────────┘    │
└────┬─────────────┘                       │
     │                                     │
     │ 4. Adaptation/Feedback              │
     ▼                                     ▼
┌──────────────────┐              ┌───────────────┐
│   User App       │◀─WebSocket──│  Push to      │
│  (Live Update)   │              │  Client       │
└──────────────────┘              └───────────────┘
                                         │
                                         │ 5. Store metrics
                                         ▼
                                  ┌───────────────┐
                                  │  TimescaleDB  │
                                  │  (Time-series)│
                                  └───────────────┘
```

### 3. AI Program Adaptation Flow

```
┌─────────────┐
│  Triggers:  │
│ - Poor perf │
│ - Low HRV   │
│ - Plateau   │
│ - User      │
│   request   │
└──────┬──────┘
       │
       │ 1. Collect context
       ▼
┌─────────────────────┐
│  Data Aggregation   │
│  Service            │
│                     │
│ ┌─────────────────┐ │
│ │Recent workouts  │ │
│ │Recovery metrics │ │
│ │Progress trends  │ │
│ │User feedback    │ │
│ └─────────────────┘ │
└──────┬──────────────┘
       │
       │ 2. Analyze
       ▼
┌─────────────────────┐      ┌─────────────┐
│  Rule-Based Filter  │      │  ML Models  │
│                     │      │             │
│ - Safety checks     │      │ - Fatigue   │
│ - Contraindications │      │ - Plateau   │
│ - Hard constraints  │      │   detection │
└──────┬──────────────┘      └──────┬──────┘
       │                            │
       │ 3. Pass to AI              │
       │ (if needed)                │
       └──────────┬─────────────────┘
                  ▼
          ┌───────────────┐
          │  LLM Gateway  │
          │               │
          │  Context +    │
          │  Reasoning    │
          │  Prompt       │
          └───────┬───────┘
                  │
                  ▼
          ┌───────────────┐
          │  Claude API   │
          │               │
          │  Analyzes all │
          │  factors and  │
          │  generates    │
          │  adaptation   │
          │  strategy     │
          └───────┬───────┘
                  │
                  │ 4. Adaptation decision
                  ▼
          ┌───────────────┐
          │  Adaptation   │
          │  Validator    │
          │               │
          │  - Safety     │
          │  - Coherence  │
          │  - Feasibility│
          └───────┬───────┘
                  │
                  │ 5. Apply changes
                  ▼
          ┌───────────────┐       ┌────────────┐
          │  Program      │──────▶│ PostgreSQL │
          │  Modifier     │       └────────────┘
          └───────┬───────┘
                  │
                  │ 6. Notify user
                  ▼
          ┌───────────────┐
          │  Push         │
          │  Notification │
          │  + Explanation│
          └───────┬───────┘
                  │
                  ▼
          ┌───────────────┐
          │  User sees    │
          │  updated      │
          │  program +    │
          │  reasoning    │
          └───────────────┘
```

### 4. Daily Check-in & AI Coaching Flow

```
┌──────────────┐
│  User wakes  │
└──────┬───────┘
       │
       │ 1. Morning notification
       ▼
┌──────────────────┐
│  Push            │
│  Notification    │
│  "How did you    │
│   sleep?"        │
└──────┬───────────┘
       │
       │ 2. User responds
       ▼
┌──────────────────┐        ┌─────────────────┐
│  Check-in Form   │───────▶│  Recovery       │
│                  │        │  Metrics        │
│ - Sleep: 7.5h    │        │  Service        │
│ - Quality: 8/10  │        │                 │
│ - Soreness: 4/10 │        │  Calculate:     │
│ - Energy: 7/10   │        │  - Readiness    │
│ - Stress: 5/10   │        │  - HRV trend    │
└──────┬───────────┘        └────────┬────────┘
       │                              │
       │                              │
       │ 3. Optional: User types message
       │    "Feeling tired, not sure about today's workout"
       │                              │
       └──────────────┬───────────────┘
                      │
                      │ 4. Context assembly
                      ▼
              ┌────────────────┐
              │ Context Builder│
              │                │
              │ ┌────────────┐ │
              │ │Recovery    │ │
              │ │data        │ │
              │ ├────────────┤ │
              │ │Recent      │ │
              │ │workouts    │ │
              │ ├────────────┤ │
              │ │Today's     │ │
              │ │planned     │ │
              │ │workout     │ │
              │ ├────────────┤ │
              │ │User        │ │
              │ │profile     │ │
              │ └────────────┘ │
              └────────┬───────┘
                       │
                       │ 5. AI coaching conversation
                       ▼
              ┌────────────────┐      ┌──────────┐
              │  LLM Gateway   │─────▶│  Claude  │
              │                │      │   API    │
              │  Prompt:       │      │          │
              │  Daily check-in│      │ Analyzes │
              │  conversation  │      │ context  │
              └────────┬───────┘      │ + user   │
                       │              │ message  │
                       │◀─────────────│          │
                       │              └──────────┘
                       │
                       │ 6. AI response
                       ▼
              ┌────────────────────────┐
              │ "I hear you. Let's     │
              │ reduce volume by 25%   │
              │ today. You'll still    │
              │ get quality work in."  │
              └────────┬───────────────┘
                       │
                       │ 7. Apply recommendation
                       ▼
              ┌────────────────┐
              │  Adaptive      │
              │  Engine        │
              │                │
              │  Modifies      │
              │  today's       │
              │  workout       │
              └────────┬───────┘
                       │
                       │ 8. Show to user
                       ▼
              ┌────────────────┐
              │  User sees:    │
              │  - AI response │
              │  - Modified    │
              │    workout     │
              │  - Explanation │
              └────────────────┘
```

## Deployment Architecture (AWS Example)

```
                          ┌───────────────────┐
                          │   Route 53 (DNS)  │
                          └─────────┬─────────┘
                                    │
                                    ▼
                          ┌───────────────────┐
                          │   CloudFront CDN  │
                          │   (Static assets, │
                          │    videos)        │
                          └─────────┬─────────┘
                                    │
                    ┌───────────────┼───────────────┐
                    │               │               │
                    ▼               ▼               ▼
           ┌─────────────┐  ┌─────────────┐  ┌─────────────┐
           │   S3        │  │ ALB         │  │ ALB         │
           │   (Static)  │  │ (API)       │  │ (WebSocket) │
           └─────────────┘  └──────┬──────┘  └──────┬──────┘
                                   │                │
                    ┌──────────────┼────────────────┘
                    │              │
                    ▼              ▼
       ┌────────────────────────────────────────┐
       │         ECS Fargate Cluster            │
       │                                        │
       │  ┌──────────┐  ┌──────────┐           │
       │  │API Task  │  │API Task  │  (Auto    │
       │  │(FastAPI) │  │(FastAPI) │   Scale)  │
       │  └──────────┘  └──────────┘           │
       │                                        │
       │  ┌──────────┐  ┌──────────┐           │
       │  │WS Task   │  │WS Task   │           │
       │  │(Socket.io│  │(Socket.io│           │
       │  └──────────┘  └──────────┘           │
       │                                        │
       │  ┌──────────┐  ┌──────────┐           │
       │  │Worker    │  │Worker    │           │
       │  │Task      │  │Task      │           │
       │  │(Celery)  │  │(Celery)  │           │
       │  └──────────┘  └──────────┘           │
       └────────┬───────────────────────────────┘
                │
                │
    ┌───────────┼───────────────────────────┐
    │           │                           │
    ▼           ▼                           ▼
┌─────────┐ ┌─────────────┐     ┌──────────────────┐
│  RDS    │ │ElastiCache  │     │  External APIs   │
│(Postgre)│ │  (Redis)    │     │                  │
│         │ │             │     │ - Claude API     │
│Multi-AZ │ │- Cache      │     │ - Stripe         │
│Replicas │ │- Sessions   │     │ - HealthKit      │
└─────────┘ │- Queue      │     │ - Whoop/Oura     │
            └─────────────┘     └──────────────────┘
                │
                │
                ▼
         ┌─────────────┐
         │  Pinecone   │
         │  (Vector DB)│
         │  (External) │
         └─────────────┘

    Monitoring & Logging:
    ┌────────────────────────────────────┐
    │ CloudWatch, Datadog, Sentry        │
    └────────────────────────────────────┘
```

## Security Architecture

```
┌──────────────────────────────────────────────────────────────┐
│                     SECURITY LAYERS                          │
├──────────────────────────────────────────────────────────────┤
│                                                              │
│  Layer 1: Network Security                                   │
│  ┌────────────────────────────────────────────────────────┐  │
│  │ - VPC with private subnets                             │  │
│  │ - Security groups (least privilege)                    │  │
│  │ - NACLs                                                 │  │
│  │ - WAF (Web Application Firewall)                       │  │
│  └────────────────────────────────────────────────────────┘  │
│                                                              │
│  Layer 2: Application Security                               │
│  ┌────────────────────────────────────────────────────────┐  │
│  │ - JWT authentication                                    │  │
│  │ - OAuth 2.0 / OIDC                                      │  │
│  │ - Rate limiting                                         │  │
│  │ - Input validation                                      │  │
│  │ - CORS policies                                         │  │
│  └────────────────────────────────────────────────────────┘  │
│                                                              │
│  Layer 3: Data Security                                      │
│  ┌────────────────────────────────────────────────────────┐  │
│  │ - Encryption at rest (AES-256)                          │  │
│  │ - Encryption in transit (TLS 1.3)                       │  │
│  │ - Field-level encryption (medical data)                 │  │
│  │ - Database encryption                                   │  │
│  │ - Secrets management (AWS Secrets Manager)              │  │
│  └────────────────────────────────────────────────────────┘  │
│                                                              │
│  Layer 4: Access Control                                     │
│  ┌────────────────────────────────────────────────────────┐  │
│  │ - RBAC (Role-Based Access Control)                      │  │
│  │ - IAM policies (AWS)                                    │  │
│  │ - MFA for admin access                                  │  │
│  │ - Audit logging                                         │  │
│  └────────────────────────────────────────────────────────┘  │
│                                                              │
│  Layer 5: Compliance                                         │
│  ┌────────────────────────────────────────────────────────┐  │
│  │ - HIPAA compliance (if applicable)                      │  │
│  │ - GDPR compliance                                       │  │
│  │ - SOC 2 Type II                                         │  │
│  │ - Regular security audits                               │  │
│  │ - Penetration testing                                   │  │
│  └────────────────────────────────────────────────────────┘  │
└──────────────────────────────────────────────────────────────┘
```

## Scalability Patterns

### Horizontal Scaling
- **API Services**: Auto-scale based on CPU/memory metrics
- **WebSocket Services**: Sticky sessions with Redis pub/sub for cross-instance messaging
- **Workers**: Scale based on queue depth

### Caching Strategy
```
Read Path:
1. Check Redis cache
   ├─ Hit: Return cached data
   └─ Miss: Query database → Cache result → Return

Write Path:
1. Write to database
2. Invalidate/update cache
3. Return to client
```

### Database Scaling
- **Read Replicas**: Distribute read load
- **Connection Pooling**: PgBouncer
- **Partitioning**: Time-series data partitioned by date
- **Sharding**: User-based sharding (future)

## Disaster Recovery

```
┌─────────────────────────────────────────────┐
│         Backup & Recovery Strategy          │
├─────────────────────────────────────────────┤
│                                             │
│  Database Backups:                          │
│  - Automated daily snapshots (RDS)          │
│  - Point-in-time recovery (35 days)         │
│  - Cross-region replication                 │
│                                             │
│  Application State:                         │
│  - Stateless services (easy recovery)       │
│  - Redis persistence (AOF + RDB)            │
│                                             │
│  Media Files:                               │
│  - S3 versioning enabled                    │
│  - Cross-region replication                 │
│                                             │
│  Recovery Targets:                          │
│  - RTO (Recovery Time Objective): < 1 hour  │
│  - RPO (Recovery Point Objective): < 5 min  │
└─────────────────────────────────────────────┘
```

This architecture provides a solid foundation for a production-grade AI fitness coaching platform with high availability, scalability, and security.
