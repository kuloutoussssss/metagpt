# Intelligent Software Factory 🚀

An AI-powered automated software development system based on multi-agent collaboration. Generate complete project code from a single sentence requirement.

## ✨ Core Features

- 🤖 **Multi-Agent Collaboration**: Product Manager, Architect, Engineer, Project Manager AI team
- 📝 **Requirement Transformation**: Automatically convert requirements into user stories, architecture design, API documentation
- 💻 **Code Generation**: Automatically generate project framework, core code, test cases
- 📊 **Real-time Monitoring**: WebSocket real-time display of AI team work progress
- 🎨 **Modern Interface**: Beautiful UI built with React + Ant Design
- 🔧 **Multi-Tech Stack**: Support for Python, Node.js, Go, Java, and more
- 🤝 **Smart Meeting System**: Automatic checkpoint meetings based on project phases
- 💾 **Cache Optimization**: Intelligent caching reduces token consumption
- 🔄 **Project Recovery**: Support for resuming project execution after interruption

## 🏗️ System Architecture

```
┌─────────────────────────────────────────────────────────┐
│                   Frontend UI (React)                   │
│              Ant Design + Monaco Editor                 │
└─────────────────────┬───────────────────────────────────┘
                      │ WebSocket
                      ▼
┌─────────────────────────────────────────────────────────┐
│                    API Layer (FastAPI)                  │
│          RESTful API + WebSocket + CORS                 │
└─────────────────────┬───────────────────────────────────┘
                      │
        ┌─────────────┴─────────────┐
        ▼                           ▼
┌──────────────┐          ┌──────────────────┐
│  Agent Layer │          │   Meeting System │
│  - PM        │          │   - Checkpoints  │
│  - Architect │          │   - Caching      │
│  - Engineer  │          │   - Makeup       │
│  - QA        │          └──────────────────┘
└──────┬───────┘
       │
       ▼
┌──────────────────┐
│   Infrastructure │
│  - Database     │
│  - Cache(Redis) │
│  - Logging      │
└──────────────────┘
```

## 🚀 Quick Start

### Option 1: One-Click Start (Recommended)

**Windows:**
```bash
# Start all services
start.bat

# Stop all services
stop.bat
```

**Linux/Mac:**
```bash
# Grant execute permissions (first time)
chmod +x start.sh stop.sh

# Start all services
./start.sh

# Stop all services
./stop.sh
```

### Option 2: Using npm scripts

```bash
# Start all services (Windows)
npm run start

# Stop all services (Windows)
npm run stop

# Use concurrently to start frontend and backend (cross-platform)
npm run dev
```

### Option 3: Manual Start

#### 1. Install Backend Dependencies

```bash
python -m venv .venv
# Windows
.venv\Scripts\activate
# Linux/Mac
source .venv/bin/activate

pip install -r requirements.txt
```

#### 2. Install Frontend Dependencies

```bash
cd frontend
npm install
# Or use pnpm
pnpm install
```

#### 3. Start Backend Service

```bash
cd backend
python main.py
```

Backend will start at `http://localhost:8000`

#### 4. Start Frontend Service

```bash
cd frontend
npm run dev
```

Frontend will start at `http://localhost:3000`

### Docker Deployment

**Windows:**
```bash
docker-deploy.bat
```

**Linux/Mac:**
```bash
chmod +x docker-deploy.sh
./docker-deploy.sh
```

For detailed deployment guide, see [DOCKER_DEPLOY.md](./DOCKER_DEPLOY.md)

## 📖 Usage Guide

### Local Development

1. **Start Services**
   ```bash
   # Windows
   start.bat

   # Linux/Mac
   ./start.sh
   ```

2. **Access Application**
   - Frontend: http://localhost:3000
   - Backend API: http://localhost:8000
   - API Docs: http://localhost:8000/docs

3. **Create Project**
   - Enter requirement description in "Create New Project" form
   - Select tech stack (Python/Node.js/Go/Java)
   - Select project type (Web Application/API Service/CLI Tool)
   - Click "Launch AI Development Team"

4. **Real-time Monitoring**
   - View AI team real-time status
   - Observe running log output
   - Track task progress

5. **Project Completion**
   - View generated documents and code
   - Download project files
   - Export code to Git repository

### Docker Deployment

**Quick Start**:
```bash
# Windows
docker-deploy.bat

# Linux/Mac
chmod +x docker-deploy.sh
./docker-deploy.sh
```

**Access Application**:
- Frontend: http://localhost:8000/static/
- Backend API: http://localhost:8000/api/
- Health Check: http://localhost:8000/api/health

## 🎯 AI Team Roles

### Zhang Ming - Product Manager
- Analyze user requirements
- Write user stories
- Competitor analysis
- Product documentation

### Li Hua - Architect
- Design system architecture
- Select technology stack
- Data model design
- API design

### Wang Wei - Engineer
- Set up project framework
- Implement core features
- Write test cases
- Code optimization

### Liu Fang - Project Manager
- Create development plan
- Progress tracking
- Resource coordination
- Project delivery

## 🤝 Smart Meeting System

The project features an intelligent checkpoint meeting system to ensure smooth progress across all phases:

### Meeting Types

| Meeting Type | Phase | Cooldown Time | Description |
|-------------|-------|---------------|-------------|
| requirement_review | Requirement Phase | 120s | Requirement confirmation and alignment |
| architecture_review | Architecture Phase | 120s | Technical architecture review |
| development_sync | Development Phase | 120s | Development progress sync |
| testing_review | Testing Phase | 120s | Test result review |
| final | Project End | - | Final project retrospective |

### Caching Mechanism

- **Status Summary Cache**: Reduces redundant status generation, lowers token consumption
- **Artifact Cache**: Caches generated documents and code snippets
- **TTL Setting**: Default 120 seconds, adjustable via `MEETING_CACHE_TTL` environment variable

### Makeup Meeting Feature

- Automatically checks if phase meetings have been held before project ends
- Missed meetings will be forcibly held to ensure project completeness
- Can be controlled via `ENABLE_MEETING_MAKEUP` environment variable

For detailed information, see [AUTOMATED_MEETINGS.md](./AUTOMATED_MEETINGS.md)

## 📁 Project Directory Structure

```
metagpt/
├── backend/                      # Backend service directory
│   ├── agents/                  # AI Agent modules
│   │   ├── agent_registry.py    # Agent registry
│   │   ├── base_agent.py        # Agent base class
│   │   ├── product_manager_v2.py    # Product Manager Agent
│   │   ├── architect_v2.py          # Architect Agent
│   │   ├── engineer_v2.py           # Engineer Agent
│   │   ├── project_manager_v2.py    # Project Manager Agent
│   │   ├── code_reviewer.py         # Code Reviewer Agent
│   │   ├── meeting_manager.py       # Meeting Manager
│   │   ├── automated_meeting.py     # Automated Meeting
│   │   └── conflict_resolver.py     # Conflict Resolver
│   ├── auth/                    # Authentication & Authorization
│   │   ├── routes.py            # Auth routes
│   │   ├── models.py            # User models
│   │   ├── crud.py              # Database operations
│   │   ├── rbac.py              # Role-based access control
│   │   └── security.py          # Security
│   ├── database/                # Database module
│   │   └── database.py          # Database connection
│   ├── llm/                     # LLM interface module
│   │   └── llm_service.py       # LLM service
│   ├── routes/                  # API routes
│   │   ├── projects.py          # Project management API
│   │   ├── tasks.py             # Task management API
│   │   ├── config.py            # Config management API
│   │   ├── meetings.py          # Meeting management API
│   │   └── ...
│   ├── websocket/               # WebSocket module
│   │   └── connection.py        # WebSocket connection manager
│   ├── middleware/              # Middleware
│   │   └── auth.py              # Auth middleware
│   ├── monitoring/              # Monitoring module
│   ├── cache.py                 # Cache manager
│   ├── redis_cache.py           # Redis cache
│   ├── config.py                # Configuration
│   ├── logger_config.py         # Logging config
│   ├── security.py              # Security config
│   ├── retry_manager.py         # Project recovery manager
│   ├── templates.py             # Template engine
│   ├── requirements.txt         # Python dependencies
│   └── main.py                  # Backend entry point
├── frontend/                    # Frontend service directory
│   ├── src/
│   │   ├── components/          # React components
│   │   │   ├── ProjectForm/     # Project creation form
│   │   │   ├── TaskList/        # Task list
│   │   │   ├── ProjectView/     # Project detail view
│   │   │   └── ...
│   │   ├── pages/               # Page components
│   │   ├── services/           # API services
│   │   ├── store/               # State management
│   │   ├── hooks/               # Custom hooks
│   │   ├── utils/               # Utility functions
│   │   ├── types/               # TypeScript types
│   │   ├── App.jsx              # Main App component
│   │   └── main.jsx             # Frontend entry
│   ├── .storybook/              # Storybook configuration
│   ├── package.json             # Node.js dependencies
│   ├── vite.config.js           # Vite configuration
│   └── index.html               # HTML template
├── tests/                       # Test directory
│   ├── conftest.py              # Test configuration
│   ├── test_base.py             # Base tests
│   ├── test_integration.py      # Integration tests
│   └── run_tests.py             # Test runner
├── monitoring/                  # Monitoring configuration
│   ├── prometheus.yml           # Prometheus config
│   └── alert.rules              # Alert rules
├── nginx/                       # Nginx configuration
│   └── nginx.conf               # Nginx config file
├── data/                        # Data directory (runtime generated)
│   ├── auth.db                  # Auth database
│   ├── cache/                   # Cache files
│   └── temp_chunks/             # Temporary chunk files
├── .env                         # Environment variables
├── .env.example                 # Environment variables example
├── .gitignore                   # Git ignore config
├── .dockerignore                # Docker ignore config
├── Dockerfile                   # Docker image build file
├── docker-compose.yml           # Docker Compose configuration
├── nginx.conf                   # Nginx configuration
├── requirements.txt              # Python dependencies
├── package.json                 # Node.js script config
├── start.bat / start.sh         # Start scripts
├── stop.bat / stop.sh           # Stop scripts
├── docker-deploy.bat            # Docker deployment script
├── README.md                    # Project documentation (Chinese)
├── README-EN.md                 # Project documentation (English)
├── DOCKER_DEPLOY.md             # Docker deployment guide
└── AUTOMATED_MEETINGS.md        # Meeting system documentation
```

## 🛠️ Tech Stack

### Backend
- **FastAPI**: High-performance web framework
- **WebSocket**: Real-time bidirectional communication
- **Pydantic**: Data validation and serialization
- **Uvicorn**: ASGI server
- **Redis**: Cache and session management
- **SQLite**: Local database
- **Python 3.11+**: Programming language

### Frontend
- **React 18**: UI framework
- **Ant Design**: UI component library
- **Monaco Editor**: Code editor
- **Vite**: Fast build tool
- **Axios**: HTTP client
- **WebSocket**: Real-time communication
- **React Router**: Route management

### DevOps
- **Docker**: Containerized deployment
- **Docker Compose**: Multi-container orchestration
- **Nginx**: Reverse proxy and static file service
- **Prometheus**: Monitoring and alerting

## 🔧 Configuration

### Environment Variables

Copy `.env.example` to `.env` and configure:

```bash
# LLM Configuration
PROVIDER_OPENAI_API_KEY=your-openai-api-key
PROVIDER_OPENAI_API_BASE=https://api.openai.com/v1
PROVIDER_OPENAI_MODELS=gpt-3.5-turbo,gpt-4

# DeepSeek Configuration (fallback)
PROVIDER_DEEPSEEK_API_KEY=your-deepseek-api-key
PROVIDER_DEEPSEEK_API_BASE=https://api.deepseek.com/v1
PROVIDER_DEEPSEEK_MODELS=deepseek-chat

# Redis Configuration
REDIS_HOST=localhost
REDIS_PORT=6379
REDIS_PASSWORD=

# CORS Configuration
ALLOWED_ORIGINS=http://localhost:3000,http://localhost:8000

# Meeting System Configuration
MEETING_INTERVAL=180              # Meeting check interval (seconds)
MEETING_CACHE_TTL=120            # Meeting cache TTL (seconds)
ENABLE_MEETING_MAKEUP=true       # Enable makeup meetings
```

### API Configuration

Backend runs on `localhost:8000` by default. To change, edit `backend/main.py`:

```python
uvicorn.run(app, host="0.0.0.0", port=8000)
```

### Frontend Proxy Configuration

To change backend address, edit `frontend/vite.config.js`:

```javascript
server: {
  port: 3000,
  proxy: {
    '/api': {
      target: 'http://localhost:8000',
      changeOrigin: true
    }
  }
}
```

## 📝 API Documentation

### Core Endpoints

| Method | Path | Description |
|--------|------|-------------|
| POST | `/api/projects` | Create new project |
| GET | `/api/projects/{project_id}` | Get project details |
| GET | `/api/projects` | Get project list |
| POST | `/api/projects/{project_id}/pause` | Pause project |
| POST | `/api/projects/{project_id}/resume` | Resume project |
| POST | `/api/tasks/{task_id}/retry` | Retry failed task |
| GET | `/api/config` | Get configuration |
| PUT | `/api/config` | Update configuration |
| GET | `/api/meetings/{project_id}` | Get meeting records |
| WS | `/ws/{project_id}` | WebSocket connection |

### Create Project Example

```bash
curl -X POST http://localhost:8000/api/projects \
  -H "Content-Type: application/json" \
  -d '{
    "requirement": "Develop a todo management system",
    "tech_stack": "Python",
    "project_type": "Web Application"
  }'
```

### WebSocket Connection Example

```javascript
const ws = new WebSocket('ws://localhost:8000/ws/{project_id}');

ws.onmessage = (event) => {
  const data = JSON.parse(event.data);
  console.log('Project update:', data);
};
```

For full API documentation, visit: http://localhost:8000/docs

## 🎨 Interface Preview

- 🎯 **Project Creation Form** - Enter requirements, select tech stack
- 📊 **AI Team Real-time Status** - Display each Agent's work progress
- 📝 **Run Log Console** - View execution logs in real-time
- 📄 **Project Results Display** - View generated documents and code
- 💾 **History Project List** - Manage and view historical projects
- 🤝 **Meeting Records** - View phase meeting content

## 🧪 Testing

```bash
# Run all tests
cd tests
python run_tests.py

# Run unit tests
python -m pytest tests/test_unit/

# Run integration tests
python -m pytest tests/test_integration.py
```

## 🔮 Future Plans

- [ ] Support more LLM providers (Claude, Gemini)
- [ ] Integrate automatic code deployment to cloud platforms
- [ ] Project template library and case library
- [ ] Multi-turn conversation to refine requirements
- [ ] Support team collaboration mode
- [ ] Code quality analysis and refactoring suggestions
- [ ] Automatic unit test generation
- [ ] Support microservice architecture generation

## 📄 License

MIT License

## 🙏 Acknowledgments

Inspired by the MetaGPT project, adopting the multi-agent collaboration philosophy.

---

**Intelligent Software Factory** - Let AI help you write code!
