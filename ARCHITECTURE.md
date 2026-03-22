# OmniScraper OS - Technical Architecture Documentation

## System Overview

OmniScraper OS is an AI-powered productivity platform that combines job search, web/video research, and personal task management. The system is built with a modern microservices-based architecture with clear separation between frontend, backend API, and AI orchestration.

## System Architecture

```
┌─────────────────────────────────────────────────────────┐
│                 Frontend (Reflex)                       │
│         Glassmorphism UI · Apple Dock Sidebar           │
│              http://localhost:3000                       │
└──────────────────────┬──────────────────────────────────┘
                       │ HTTP REST API (port 8001)
┌──────────────────────▼──────────────────────────────────┐
│               Backend API (FastAPI)                      │
│    /api/jobs · /api/notes · /api/todos · /api/search    │
│              http://localhost:8001                       │
└──────────────────────┬──────────────────────────────────┘
                       │ Function Calls
┌──────────────────────▼──────────────────────────────────┐
│           AI Orchestration (LangGraph)                   │
│  ┌──────────┐  ┌──────────────┐  ┌───────────────┐      │
│  │JobAgent  │  │SearchAgent   │  │ManagerAgent   │      │
│  │(SerpApi) │  │(Google APIs) │  │(Database)     │      │
│  └──────────┘  └──────────────┘  └───────────────┘      │
└──────────────────────┬──────────────────────────────────┘
                       │ SQLAlchemy ORM
┌──────────────────────▼──────────────────────────────────┐
│            Database (PostgreSQL)                         │
│          jobs · notes · todos tables                     │
└─────────────────────────────────────────────────────────┘
```

## Stack Tecnologico

### Backend
- **FastAPI**: Web framework per API REST con validazione automatica
- **SQLAlchemy**: ORM per interazione con database PostgreSQL
- **PostgreSQL**: Database relazionale principale
- **Pydantic v2**: Validazione dati e serializzazione
- **LangGraph**: Orchestrazione di agenti AI per routing intelligente

### AI & External APIs
- **SerpApi**: Google Jobs engine per ricerca lavori
- **Google Custom Search API**: Ricerca web generalista
- **YouTube Data API v3**: Ricerca video specifici
- **LangChain**: Framework per integrazione AI (utilizzato da LangGraph)

### Frontend
- **Reflex**: Framework Python-to-React per UI reattiva
- **Glassmorphism**: Design system con effetti vetro e blur
- **CSS Custom Properties**: Theming system for dark/light mode
- **Inter Font**: Modern and readable typography

### Development & Testing
- **PyTest**: Testing framework with fixtures
- **SQLite**: In-memory database for isolated tests
- **httpx**: Asynchronous HTTP client for API calls
- **Uvicorn**: ASGI server for FastAPI

## Project Structure

### Core Components (`app/core/`)

#### `config.py`
Centralized configuration management:
- Environment variable loading via `pydantic-settings`
- Type validation for security
- Settings cache with `@lru_cache()`

#### `database.py`
Setup database e dependency injection:
- Engine SQLAlchemy con pool connection
- Session factory per transazioni
- Base declarative per modelli ORM
- Dependency `get_db()` per FastAPI

#### `security.py`
Security utilities:
- API key masking for secure logging
- Input sanitization to prevent XSS
- Search query cleaning to prevent injection

### Data Layer (`app/models/`)

#### `database.py` - ORM Models
Defines domain entities:

```python
class Job(Base):
    """Rappresenta un annuncio di lavoro da SerpApi o inserito manualmente."""
    __tablename__ = "jobs"
    # Campi: id, title, company, location, salary_range, post_date, 
    # source_url, status, created_at
    # Relazione 1-N con Note

class Note(Base):
    """Nota libera, opzionalmente collegata a un Job specifico."""
    __tablename__ = "notes"
    # Campi: id, title, content, tags, created_at, linked_job_id (FK)

class Todo(Base):
    """Todo item with 4 priority levels."""
    __tablename__ = "todos"
    # Fields: id, task, priority, deadline, is_completed, created_at
```

#### `schemas.py` - Pydantic Models
Schema per validazione API:
- **Base**: Campi comuni condivisi
- **Create**: Dati accettati in POST
- **Update**: Campi opzionali per PATCH
- **Response**: Shape completa per il client

### AI Orchestration (`app/agents/`)

#### `orchestrator.py` - LangGraph Router
Graph centrale che instrada richieste agli agenti appropriati:

```python
def router(state: OmniScraperState) -> str:
    """Ispeziona state["active_agent"] e instrada al nodo corretto."""
    routing_map = {
        "job": "job_agent",
        "search": "search_agent", 
        "manager": "manager_agent"
    }
```

#### `job_agent.py` - SerpApi Integration
Agent specialized in job search:
- SerpApi Google Jobs engine integration
- Search query sanitization
- Location keyword handling (remote, hybrid, etc.)
- Result normalization to structured format

#### `search_agent.py` - Google APIs Integration
Agent for web and video search:
- **Web Search**: Google Custom Search Engine
- **Video Search**: YouTube Data API v3
- Backend switching based on `search_type` parameter
- Unified result handling

#### `manager_agent.py` - Database Operations
Agent for CRUD operations on Notes and Todo:
- Business logic for todo priorities
- Intelligent ordering (critical → high → medium → low)
- Job-Note relationship management
- Input sanitization for security

### API Layer (`app/api/`)

#### Design Patterns
- **Router Pattern**: Each entity has its own separate router
- **Dependency Injection**: Database session via `Depends(get_db)`
- **Error Handling**: Semantic HTTP status codes
- **Validation**: Automatic via Pydantic schemas
- **Pagination**: Standardized `skip` and `limit` parameters

#### Endpoints Structure
```
/api/jobs/
├── GET /search (JobAgent via LangGraph)
├── POST / (create)
├── GET / (list with filters)
├── GET /{id} (retrieve)
├── PATCH /{id} (update)
└── DELETE /{id} (delete)

/api/notes/
├── POST / (create)
├── GET / (list with tag/job filters)  
├── GET /{id} (retrieve)
├── PATCH /{id} (update)
└── DELETE /{id} (delete)

/api/todos/
├── POST / (create)
├── GET / (list with priority/completion filters)
├── GET /{id} (retrieve)
├── PATCH /{id} (update)
├── PATCH /{id}/complete (mark completed)
└── DELETE /{id} (delete)

/api/search/
└── GET /?query=&search_type=web|video (SearchAgent via LangGraph)
```

### Frontend Architecture (`app/ui/`)

#### `state.py` - Global Reactive State
State management centralizzato con Reflex. I modelli dati (`Job`, `Note`, `Todo`, `SearchResultItem`, `JobSearchResult`) estendono `rx.Base` — **obbligatorio** in Reflex 0.8.x per la serializzazione WebSocket dello stato. La migrazione a `pydantic.BaseModel` è prevista per Reflex 0.9.0.

```python
class Job(rx.Base):
    id: int = 0
    title: str = ""
    company: str = ""
    # ...

class AppState(rx.State):
    # Navigation
    active_page: str = "dashboard"

    # Theme
    is_dark_mode: bool = True

    # Data collections
    jobs: List[Job] = []
    notes: List[Note] = []
    todos: List[Todo] = []

    # Computed properties
    @rx.var
    def filtered_todos(self) -> List[Todo]:
        """Todo filtrati con incomplete prima, completati in fondo."""
```

#### Design System Features
- **Glassmorphism**: Effetti vetro con `backdrop-filter: blur()`
- **Apple Dock Sidebar**: 72px fixed sidebar con navigation pills
- **Dark/Light Mode**: CSS custom properties con persistenza localStorage
- **Priority Color Coding**: Verde→Ambra→Arancione→Rosso per low→critical
- **Micro-interactions**: Hover states, smooth transitions, scale effects

#### Component Architecture
- **Atomic Design**: Separazione componenti/pages
- **State-driven**: UI reattiva a cambiamenti di AppState  
- **Event Handling**: Click handlers che aggiornano stato + chiamano API
- **Conditional Rendering**: `rx.cond()` per logica UI

### Testing Strategy (`tests/`)

#### Test Categories
1. **Unit Tests**: Singoli componenti in isolamento
2. **Integration Tests**: API endpoints con database reale
3. **Agent Tests**: LangGraph agents con API esterne mock-ate

#### Key Features
- **In-memory SQLite**: Test database isolato e veloce
- **Dependency Override**: `app.dependency_overrides[get_db]` per test DB
- **API Mocking**: `@patch` per SerpApi, Google APIs
- **Fixtures**: Setup/teardown automatico con PyTest
- **Coverage**: Validazione che tutti i path siano testati

## Flusso di Dati

### 1. Job Search Flow
```
User Query → Reflex UI → FastAPI /api/jobs/search → 
LangGraph Orchestrator → JobAgent → SerpApi → 
Normalized Results → FastAPI Response → Reflex UI Update
```

### 2. CRUD Operations Flow  
```
User Action → Reflex Event Handler → 
httpx API Call → FastAPI Router → 
SQLAlchemy ORM → PostgreSQL → 
Response → Reflex State Update → UI Re-render
```

### 3. AI Agent Routing
```
API Request → LangGraph router() function → 
state["active_agent"] inspection → 
Appropriate Agent.run(state) → 
External API calls or DB operations → 
State updated with results → Response
```

## Security

### API Key Management
- All keys are loaded from `.env` file
- `mask_api_key()` for secure logging
- Never hard-coded in source code
- Presence validation in `Settings` class

### Input Validation
- **Frontend**: Reflex form validation
- **Backend**: Pydantic schema validation
- **Sanitization**: HTML escape, null byte removal
- **Query Cleaning**: Rimozione caratteri injection

### Database Security
- **SQLAlchemy ORM**: Query parametrizzate automatiche
- **No Raw SQL**: Prevenzione SQL injection
- **Transaction Isolation**: Rollback automatico su errori
- **Connection Pooling**: Efficient connection management

### CORS Configuration
- Restricted origins in `ALLOWED_ORIGINS`
- Credential support per auth future
- Preflight requests handling
- Development vs Production settings

## Performance Considerations

### Database Optimizations
- **Indexes**: Campi di ricerca frequente (title, priority, created_at)
- **Connection Pool**: SQLAlchemy engine with `pool_pre_ping=True`
- **Lazy Loading**: Relationships loaded on-demand
- **Query Optimization**: Filtering + ordering + pagination

### Frontend Performance
- **State Management**: Computed vars per derived data
- **Component Memoization**: Reflex automatic re-render optimization
- **Asset Loading**: CSS/fonts cached, minimal dependencies
- **API Batching**: Single requests per page load

### Caching Strategy
- **Settings Cache**: `@lru_cache()` per configuration
- **Agent Instances**: Singleton pattern per LangGraph nodes
- **Theme Persistence**: localStorage per user preferences

## Deployment Architecture

### Development Environment
```
Terminal 1: uvicorn main:app --reload --port 8001
Terminal 2: reflex run
PostgreSQL: localhost:5432/omniscraper
```
Reflex usa le porte di default: frontend 3000, backend WebSocket 8000.

### Production Considerations
- **Reverse Proxy**: Nginx per SSL termination e load balancing
- **Database**: PostgreSQL cluster con replication
- **Environment Variables**: Secure secrets management
- **Process Management**: systemd o Docker containers
- **Monitoring**: Health checks, logging, metrics
- **CDN**: Static assets delivery optimization

## Extensibility

### Adding New Agents
1. Create new agent in `app/agents/new_agent.py`
2. Implement `run(state: dict) -> dict` method
3. Add route in `orchestrator.router()`
4. Register node in `build_graph()`

### New External APIs
1. Add configuration in `config.py`
2. Implement client wrapper with error handling
3. Add specific sanitization/validation
4. Create mocks for testing

### Database Schema Evolution
1. Update models in `database.py`
2. Create migration scripts (Alembic recommended)
3. Update Pydantic schemas
4. Modify test fixtures

### UI Component Expansion
1. Follow atomic design pattern
2. Respect design system tokens
3. Implement responsive behavior
4. Add accessibility features

## Monitoring & Debugging

### Logging Strategy
- **FastAPI**: Automatic request/response logging
- **SQLAlchemy**: Query logging (`echo=True` in development)
- **Agent Operations**: Custom logging per external API calls
- **Error Tracking**: Exception details con stack traces

### Health Checks
- `GET /health` endpoint per service availability
- Database connection verification
- External API connectivity tests
- Memory/CPU usage monitoring

### Development Tools
- **FastAPI Docs**: `/docs` e `/redoc` per API exploration
- **Reflex Dev Tools**: Hot reloading e component inspection
- **Database Admin**: pgAdmin o similar per query debugging
- **API Testing**: Thunder Client, Postman per endpoint testing
