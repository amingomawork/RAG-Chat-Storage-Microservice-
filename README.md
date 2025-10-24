# RAG Chat Storage Microservice

A production-ready FastAPI microservice for storing and managing chat sessions with RAG (Retrieval-Augmented Generation) capabilities using ChromaDB.

## Setup Instructions



### 1. Start the Services
```bash
# Build and start all services
docker compose up --build -d

# Check if all services are running
docker compose ps
```

### 2. Verify Installation
```bash
# Check application health
curl http://localhost:8000/api/v1/health/

# Run tests
docker exec training-app-1 python -m pytest tests/ -v
```

## Environment Variables

Create a `.env` file based on `.env.example`:

```env
# Database Configuration
DATABASE_URL=postgresql://postgres:password@postgres:5432/chat_storage
POSTGRES_DB=chat_storage
POSTGRES_USER=postgres
POSTGRES_PASSWORD=password

# Redis Configuration
REDIS_URL=redis://redis:6379/0

# API Configuration
API_KEY=your-secret-api-key-here  # ⚠️ SET YOUR OWN API KEY

# Security
SECRET_KEY=your-secret-key-for-jwt-tokens  # ⚠️ SET YOUR OWN SECRET KEY

# Application Configuration
DEBUG=False
HOST=0.0.0.0
PORT=8000
LOG_LEVEL=INFO

# Rate Limiting
RATE_LIMIT_PER_MINUTE=60

# CORS Configuration
ALLOWED_ORIGINS=http://localhost:3000,http://localhost:8080,http://localhost:3001

# ChromaDB Configuration
CHROMA_PERSIST_DIRECTORY=/app/chroma_db
CHROMA_COLLECTION_NAME=documents

# OpenAI Configuration (optional)
OPENAI_API_KEY=your-openai-api-key-here

# pgAdmin Configuration
PGADMIN_DEFAULT_EMAIL=admin@example.com
PGADMIN_DEFAULT_PASSWORD=admin
```

## API Endpoints

### Health Check
- `GET /api/v1/health/` - Basic health check
- `GET /api/v1/health/ready` - Readiness check

### Session Management
- `POST /api/v1/sessions/` - Create session
- `GET /api/v1/sessions/` - List sessions (with user_id filter)
- `GET /api/v1/sessions/{id}` - Get specific session
- `PUT /api/v1/sessions/{id}` - Update session
- `DELETE /api/v1/sessions/{id}` - Delete session

### Message Management
- `POST /api/v1/messages/` - Create message
- `GET /api/v1/messages/session/{session_id}` - Get messages (with pagination)

### RAG System
- `POST /api/v1/rag/documents` - Add documents to knowledge base
- `GET /api/v1/rag/search` - Search documents
- `POST /api/v1/rag/generate` - Generate RAG responses

## Testing

```bash
# Run all tests
docker exec training-app-1 python -m pytest tests/ -v

# Run specific test file
docker exec training-app-1 python -m pytest tests/test_auth_pytest.py -v

# Run with coverage
docker exec training-app-1 python -m pytest tests/ --cov=app
```


## Security

- **API Key Authentication**: All endpoints require `X-API-Key` header
- **Rate Limiting**: Configurable per endpoint
- **CORS**: Configurable origins
- **Input Validation**: Pydantic schemas

## Example Usage

### Create a Session
```bash
curl -X POST "http://localhost:8000/api/v1/sessions/" \
  -H "X-API-Key: your-api-key" \
  -H "Content-Type: application/json" \
  -d '{"user_id": "user123", "title": "My Chat Session"}'
```

### Add a Message
```bash
curl -X POST "http://localhost:8000/api/v1/messages/" \
  -H "X-API-Key: your-api-key" \
  -H "Content-Type: application/json" \
  -d '{"session_id": 1, "sender": "user", "content": "Hello!"}'
```

### Add Documents to RAG
```bash
curl -X POST "http://localhost:8000/api/v1/rag/documents" \
  -H "X-API-Key: your-api-key" \
  -H "Content-Type: application/json" \
  -d '[{"content": "Python is a programming language", "title": "Python Basics"}]'
```

### Generate RAG Response
```bash
curl -X POST "http://localhost:8000/api/v1/rag/generate?query=What%20is%20Python?" \
  -H "X-API-Key: your-api-key"
```

#


## Development

```bash
# View logs
docker compose logs -f app

# Restart services
docker compose restart

# Stop all services
docker compose down

# Clean up (removes volumes)
docker compose down -v
```