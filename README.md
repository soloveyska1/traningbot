# AI Fitness Coach / Mentor - Personal Training Bot

**Персонализированный AI-тренер, наставник и мотиватор с учётом особенностей здоровья.**

---

## Telegram Bot (Рабочий прототип)

### Быстрый старт

```bash
# 1. Установи зависимости
pip install -r requirements.txt

# 2. Запусти бота
python main.py
```

Бот уже настроен с токеном и готов к работе!

### Возможности бота

- **Персонализированный онбординг** - учитывает ДЦП, проблемы с сосудами, геморрой
- **Утренний чек-ин** - сон, энергия, симптомы → расчёт готовности
- **AI-генерация тренировок** - под твои особенности и состояние
- **Система безопасности** - автоматические ограничения и предупреждения
- **Трекинг прогресса** - стрики, рекорды, статистика
- **Чат с AI-тренером** - можно задать любой вопрос

### Команды

```
/start    - Начать работу
/menu     - Главное меню
/workout  - Тренировка на сегодня
/checkin  - Утренний чек-ин
/progress - Мой прогресс
/coach    - Чат с тренером
/help     - Справка
```

---

## Technical Architecture

**A comprehensive, AI-powered personalized fitness coaching platform that generates complete training programs, adapts dynamically to user progress, and provides psychological support for sustainable fitness transformation.**

---

## Overview

This repository contains the complete technical architecture and implementation specifications for building a production-ready AI fitness coaching platform. The system uses state-of-the-art LLMs (Claude 3.5 Sonnet), machine learning models, and evidence-based exercise science to deliver highly personalized fitness coaching at scale.

### Key Features

- **Highly Personalized Programs**: Medical history, fitness level, goals, and preferences drive every decision
- **AI-Powered Intelligence**: LLMs generate complete programs and provide conversational coaching
- **Dynamic Adaptation**: Real-time workout modifications based on performance, recovery, and feedback
- **Comprehensive Health Tracking**: Training, recovery, nutrition, sleep, and mental state
- **Motivational Support**: Psychology-based coaching and habit formation strategies
- **Safety First**: Medical screening, contraindication checking, and conservative programming

---

## Documentation Structure

### 📚 Core Architecture Documents

1. **[ARCHITECTURE.md](./ARCHITECTURE.md)** - *START HERE*
   - Complete system architecture overview
   - Tech stack decisions (Backend, Frontend, Database, AI/ML)
   - Core modules design (User Profile, Program Generator, Progress Tracker, etc.)
   - Data models and schemas
   - AI integration strategy (when to use rules vs ML vs LLM)
   - User experience flows

2. **[DATABASE_SCHEMA.sql](./DATABASE_SCHEMA.sql)**
   - Production-ready PostgreSQL schema
   - TimescaleDB for time-series data
   - All tables, indexes, and constraints
   - Useful functions and triggers
   - Sample data and views

3. **[API_SPECIFICATION.md](./API_SPECIFICATION.md)**
   - Complete REST API documentation
   - All endpoints with request/response examples
   - WebSocket API for real-time features
   - Authentication and rate limiting
   - Error handling

4. **[SYSTEM_ARCHITECTURE_DIAGRAM.md](./SYSTEM_ARCHITECTURE_DIAGRAM.md)**
   - Visual system architecture
   - Data flow diagrams
   - Deployment architecture (AWS example)
   - Security architecture
   - Scalability patterns

### 🛠️ Implementation Guides

5. **[PROMPT_TEMPLATES.py](./PROMPT_TEMPLATES.py)**
   - Production-ready LLM prompts
   - Program generation, daily check-ins, adaptations, motivation
   - Prompt engineering best practices
   - Validation and token management

6. **[CODE_EXAMPLES.py](./CODE_EXAMPLES.py)**
   - Practical code implementations
   - LLM client with caching and error handling
   - AI program generator service
   - Adaptive workout engine
   - Readiness calculator
   - FastAPI endpoints
   - Background jobs (Celery)

7. **[IMPLEMENTATION_ROADMAP.md](./IMPLEMENTATION_ROADMAP.md)**
   - 6-phase development plan (44 weeks)
   - Week-by-week task breakdown
   - Success criteria for each phase
   - Team structure recommendations
   - Risk mitigation strategies

---

## Quick Start Guide

### For Product Managers / Stakeholders

1. Read **[ARCHITECTURE.md](./ARCHITECTURE.md)** sections:
   - Executive Summary
   - Tech Stack (high-level)
   - Core Modules Architecture
   - User Experience Flow

2. Review **[IMPLEMENTATION_ROADMAP.md](./IMPLEMENTATION_ROADMAP.md)**:
   - Understand the 6-phase rollout
   - Review success metrics
   - Assess team requirements

### For Software Architects

1. Deep dive into **[ARCHITECTURE.md](./ARCHITECTURE.md)**:
   - Study all core modules in detail
   - Understand data models
   - Review AI integration strategy

2. Study **[SYSTEM_ARCHITECTURE_DIAGRAM.md](./SYSTEM_ARCHITECTURE_DIAGRAM.md)**:
   - Understand service interactions
   - Review deployment architecture
   - Study scalability patterns

3. Review **[DATABASE_SCHEMA.sql](./DATABASE_SCHEMA.sql)**:
   - Understand data modeling decisions
   - Review indexes and performance optimizations

### For Backend Engineers

1. Start with **[DATABASE_SCHEMA.sql](./DATABASE_SCHEMA.sql)**
   - Understand the data model
   - Set up local database

2. Study **[CODE_EXAMPLES.py](./CODE_EXAMPLES.py)**:
   - See practical implementations
   - Understand LLM integration patterns
   - Review adaptive algorithm logic

3. Reference **[API_SPECIFICATION.md](./API_SPECIFICATION.md)**:
   - Understand API contracts
   - Implement endpoints

4. Review **[PROMPT_TEMPLATES.py](./PROMPT_TEMPLATES.py)**:
   - Understand LLM prompt patterns
   - Implement AI features

### For Frontend Engineers

1. Review **[ARCHITECTURE.md](./ARCHITECTURE.md)**:
   - Frontend architecture section
   - User Experience Flow section

2. Study **[API_SPECIFICATION.md](./API_SPECIFICATION.md)**:
   - Understand API contracts
   - Review request/response formats
   - WebSocket API for real-time features

3. Reference **[ARCHITECTURE.md](./ARCHITECTURE.md)** UX flows:
   - Onboarding journey
   - Daily interaction pattern
   - Workout session flow

### For ML Engineers

1. Read **[ARCHITECTURE.md](./ARCHITECTURE.md)**:
   - AI/ML Stack section
   - AI Integration Strategy section
   - When to use ML vs LLM

2. Study **[CODE_EXAMPLES.py](./CODE_EXAMPLES.py)**:
   - Adaptive engine implementation
   - ML model integration patterns

3. Review **[PROMPT_TEMPLATES.py](./PROMPT_TEMPLATES.py)**:
   - LLM prompt engineering
   - Context building strategies

---

## Tech Stack Summary

### Backend
- **API**: FastAPI (Python)
- **Database**: PostgreSQL + TimescaleDB
- **Cache**: Redis
- **Queue**: Celery + Redis
- **LLM**: Anthropic Claude 3.5 Sonnet
- **ML**: PyTorch, scikit-learn
- **Vector DB**: Pinecone

### Frontend
- **Web**: Next.js (React)
- **Mobile**: React Native + Expo
- **State**: Zustand + TanStack Query
- **UI**: Tailwind CSS + shadcn/ui

### Infrastructure
- **Cloud**: AWS (ECS Fargate, RDS, S3, CloudFront)
- **Monitoring**: Datadog, Sentry, ELK
- **Auth**: Auth0 / AWS Cognito

---

## Development Phases

### Phase 1: MVP (Weeks 1-8)
Core features: User management, medical screening, exercise library, template-based programs, workout logging.

### Phase 2: AI Integration (Weeks 9-14)
AI-powered program generation, daily check-ins, basic adaptive algorithm.

### Phase 3: Mobile & Enhanced (Weeks 15-20)
Mobile app, wearable integration, progress tracking, nutrition module.

### Phase 4: Advanced Features (Weeks 21-28)
ML models, computer vision form analysis, vector search, advanced adaptations.

### Phase 5: Scale & Optimize (Weeks 29-36)
Performance optimization, scalability improvements, UX polish.

### Phase 6: Business Features (Weeks 37-44)
Payments, admin dashboard, optional community features.

---

## Key Design Decisions

### Why Claude over GPT-4?
- Superior reasoning for medical considerations
- Larger context window (200K tokens) for complete user history
- Better at following complex system prompts
- Strong safety characteristics

### Why PostgreSQL?
- JSONB for flexible health data
- Strong ACID compliance for medical data
- Excellent time-series support with TimescaleDB
- Mature ecosystem

### Why FastAPI?
- Async/await for high performance
- Automatic OpenAPI documentation
- Excellent type safety with Pydantic
- Modern Python patterns

### Why React Native?
- Code sharing with web frontend (70%+)
- Faster development cycle
- Mature ecosystem with strong community
- Native performance where needed

---

## AI Integration Philosophy

**Hybrid Approach: Rules + ML + LLM**

1. **Rule-based** for:
   - Medical contraindications
   - Safety checks
   - Simple calculations
   - Deterministic logic

2. **ML Models** for:
   - Fatigue prediction
   - Plateau detection
   - Injury risk scoring
   - Pattern recognition

3. **LLMs** for:
   - Program generation (creative synthesis)
   - Complex adaptations (multiple factors)
   - Conversational coaching
   - Explaining decisions
   - Ambiguous situations

This ensures safety, cost-efficiency, and optimal user experience.

---

## Safety & Compliance

### Medical Safety
- Comprehensive medical screening (PAR-Q+)
- Exercise contraindication checking
- Conservative programming for beginners
- Physician clearance for high-risk users
- Pain detection and workout termination

### Data Security
- HIPAA compliance (if handling PHI)
- Encryption at rest (AES-256) and in transit (TLS 1.3)
- Field-level encryption for sensitive data
- Regular security audits
- GDPR compliance

### AI Safety
- Validation layer for all AI-generated programs
- Human-in-the-loop for initial rollout
- Transparent reasoning shown to users
- Bias testing
- Harmful content detection

---

## Success Metrics

### Product Metrics
- **Onboarding completion**: >70%
- **Program adherence**: >60% in first 4 weeks
- **User retention**: >50% D30
- **NPS score**: >50

### Technical Metrics
- **API response time**: p95 < 200ms
- **Uptime**: 99.9%
- **LLM costs**: <$1/user/month
- **Error rate**: <1%

### Business Metrics
- **Free-to-paid conversion**: >20%
- **Monthly churn**: <5%
- **LTV/CAC ratio**: >3
- **MRR growth**: 20%+ month-over-month

---

## Getting Started with Implementation

### Prerequisites
- Python 3.11+
- Node.js 18+
- PostgreSQL 15+
- Redis 7+
- Anthropic API key
- AWS account (for deployment)

### Local Development Setup

```bash
# 1. Clone repository
git clone <repo-url>
cd traningbot

# 2. Set up backend
cd backend
python -m venv venv
source venv/bin/activate  # or venv\Scripts\activate on Windows
pip install -r requirements.txt

# 3. Set up database
createdb aifitnesscoach_dev
psql aifitnesscoach_dev < ../DATABASE_SCHEMA.sql

# 4. Configure environment
cp .env.example .env
# Edit .env with your API keys and configuration

# 5. Run backend
uvicorn main:app --reload

# 6. Set up frontend (new terminal)
cd ../frontend
npm install
npm run dev

# 7. Set up mobile (optional, new terminal)
cd ../mobile
npm install
expo start
```

### Environment Variables

```bash
# Backend (.env)
DATABASE_URL=postgresql://user:password@localhost/aifitnesscoach_dev
REDIS_URL=redis://localhost:6379
ANTHROPIC_API_KEY=your_api_key_here
JWT_SECRET=your_secret_here
AWS_ACCESS_KEY_ID=your_aws_key
AWS_SECRET_ACCESS_KEY=your_aws_secret
S3_BUCKET=your-bucket-name
```

---

## Contributing

This is an architectural specification. If implementing:

1. Follow the architecture as specified
2. Document deviations with clear rationale
3. Maintain security and safety standards
4. Write comprehensive tests
5. Update documentation as you build

---

## License

This architectural documentation is provided as-is for educational and implementation purposes.

---

## Contact & Support

For questions about this architecture:
- Review the documentation thoroughly
- Check the implementation roadmap
- Refer to code examples for practical guidance

---

## Acknowledgments

This architecture incorporates best practices from:
- Exercise science and periodization theory
- Modern AI/LLM application design
- Production SaaS architectures
- Health tech compliance standards
- User experience research in fitness apps

---

**Ready to build the future of fitness coaching? Start with [ARCHITECTURE.md](./ARCHITECTURE.md) and follow the [IMPLEMENTATION_ROADMAP.md](./IMPLEMENTATION_ROADMAP.md).**

*This is a living document. Update as the system evolves.*
